"""Brick 246 (Glion v8.1.0 / Suite 263) — PythonSandboxCrucible (`Glion[PythonSandbox-Crucible]`).

Pure Python 3 standard library (`dependencies = []`) two-layer defense-in-depth
execution crucible for safely testing organism-generated Python code:

  Layer 1 — Static AST Security Scanner (`ASTSafetyScanner`):
    - Rejects syntax errors before spawning any subprocess.
    - Enforces a strict pure-Python stdlib import allowlist (math, itertools,
      functools, collections, heapq, bisect, statistics, decimal, fractions,
      string, re, json, dataclasses, typing, enum, operator, random, hashlib,
      copy, array).
    - Blocks dangerous builtins (`eval`, `exec`, `compile`, `__import__`, `open`,
      `input`, `breakpoint`, `globals`, `locals`, `vars`, `getattr`, `setattr`,
      `delattr`) and dunder sandbox-escape attribute traversals (`__subclasses__`,
      `__globals__`, `__builtins__`, `__class__`, `__bases__`, `__mro__`,
      `__code__`, `__closure__`, `__loader__`, `__spec__`, `__dict__`).

  Layer 2 — Isolated Subprocess Crucible (`SandboxedPythonCrucible`):
    - Executes candidate code + JSON-encoded test specs inside `python3 -I`
      with a stripped environment, empty temporary working directory, POSIX
      `resource.setrlimit` (`RLIMIT_CPU`, `RLIMIT_FSIZE=0`), restricted child
      builtins, hard wall-clock timeout, and strict stdout/stderr truncation.
    - Returns structured `CrucibleExecutionResult` with error type and traceback
      tail so downstream bricks can perform closed-loop self-repair.
    - Wrapped in `Order1ModelProtocol` + universal `GlionShell` safety membrane.
"""

from __future__ import annotations

import ast
import json
import os
import subprocess
import selectors
import sys
import tempfile
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from sim_env.recursive_organism_composition import GlionShell

SAFE_STDLIB_IMPORTS = frozenset(
    {
        "array",
        "bisect",
        "collections",
        "copy",
        "dataclasses",
        "decimal",
        "enum",
        "fractions",
        "functools",
        "hashlib",
        "heapq",
        "itertools",
        "json",
        "math",
        "operator",
        "random",
        "re",
        "statistics",
        "string",
        "typing",
    }
)

FORBIDDEN_CALLS = frozenset(
    {
        "__import__",
        "breakpoint",
        "compile",
        "delattr",
        "eval",
        "exec",
        "getattr",
        "globals",
        "input",
        "locals",
        "open",
        "setattr",
        "vars",
    }
)

FORBIDDEN_DUNDER_ATTRS = frozenset(
    {
        "__bases__",
        "__builtins__",
        "__class__",
        "__closure__",
        "__code__",
        "__dict__",
        "__globals__",
        "__import__",
        "__loader__",
        "__mro__",
        "__spec__",
        "__subclasses__",
    }
)


class ASTSafetyScanner:
    """Static AST guard rejecting unsafe imports, builtins, and dunder escapes."""

    def __init__(self, allowed_imports: frozenset[str] = SAFE_STDLIB_IMPORTS) -> None:
        self.allowed_imports = allowed_imports

    def scan(self, code: str) -> Tuple[bool, str]:
        if not code or not code.strip():
            return False, "empty_code"
        try:
            tree = ast.parse(code)
        except SyntaxError as exc:
            return False, f"syntax_error:line_{exc.lineno}"

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top not in self.allowed_imports:
                        return False, f"forbidden_import:{top}"
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")[0]
                if node.level != 0 or mod not in self.allowed_imports:
                    return False, f"forbidden_import:{mod or 'relative'}"
            elif isinstance(node, ast.Attribute):
                if node.attr in FORBIDDEN_DUNDER_ATTRS:
                    return False, f"forbidden_attr:{node.attr}"
            elif isinstance(node, ast.Name):
                if node.id in FORBIDDEN_DUNDER_ATTRS:
                    return False, f"forbidden_name:{node.id}"
            elif isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id in FORBIDDEN_CALLS:
                    return False, f"forbidden_call:{fn.id}"
                if isinstance(fn, ast.Attribute) and fn.attr in FORBIDDEN_CALLS:
                    return False, f"forbidden_call:{fn.attr}"
        return True, "ok"


@dataclass(frozen=True)
class CrucibleTestSpec:
    """Declarative pure-JSON test specification for a candidate Python function."""

    task_id: str
    entry_point: str
    test_cases: Tuple[Tuple[Tuple[Any, ...], Any], ...]
    atol: float = 1e-6


@dataclass(frozen=True)
class CrucibleExecutionResult:
    """Structured outcome from running candidate code inside the sandbox crucible."""

    task_id: str
    passed: bool
    tests_passed: int
    tests_total: int
    ast_blocked: bool = False
    timed_out: bool = False
    violation_reason: str = ""
    error_type: str = ""
    traceback_tail: str = ""
    stdout_truncated: bool = False
    elapsed_ms: float = 0.0


# Child runner executed inside `python3 -I` with restricted builtins and RLIMIT guards.
_CHILD_RUNNER_SCRIPT = r"""
import io
import json
import math
import sys
import traceback

try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
except Exception:
    pass

ALLOWED_IMPORTS = {
    "array", "bisect", "collections", "copy", "dataclasses", "decimal",
    "enum", "fractions", "functools", "hashlib", "heapq", "itertools",
    "json", "math", "operator", "random", "re", "statistics", "string", "typing",
}

_real_import = __import__
def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
    top = str(name).split(".")[0]
    if level != 0 or top not in ALLOWED_IMPORTS:
        raise ImportError(f"Sandbox blocked import: {name}")
    return _real_import(name, globals, locals, fromlist, level)

SAFE_BUILTINS = {
    "abs": abs, "all": all, "any": any, "bool": bool, "bytearray": bytearray,
    "bytes": bytes, "callable": callable, "chr": chr, "complex": complex,
    "dict": dict, "divmod": divmod, "enumerate": enumerate, "filter": filter,
    "float": float, "frozenset": frozenset, "hash": hash, "hex": hex, "int": int,
    "isinstance": isinstance, "issubclass": issubclass, "iter": iter, "len": len,
    "list": list, "map": map, "max": max, "min": min, "next": next, "object": object,
    "oct": oct, "ord": ord, "pow": pow, "print": print, "range": range, "repr": repr,
    "reversed": reversed, "round": round, "set": set, "slice": slice, "sorted": sorted,
    "str": str, "sum": sum, "tuple": tuple, "type": type, "zip": zip,
    "Exception": Exception, "ValueError": ValueError, "TypeError": TypeError,
    "KeyError": KeyError, "IndexError": IndexError, "ZeroDivisionError": ZeroDivisionError,
    "RuntimeError": RuntimeError, "AssertionError": AssertionError, "StopIteration": StopIteration,
    "__import__": _safe_import, "__build_class__": __build_class__, "__name__": "__sandbox__",
}

def _approx_eq(a, b, atol):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(float(a), float(b), abs_tol=atol, rel_tol=1e-6)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_approx_eq(x, y, atol) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_approx_eq(a[k], b[k], atol) for k in a)
    return a == b

def main():
    payload = json.loads(sys.stdin.read())
    code = payload["code"]
    entry = payload["entry_point"]
    cases = payload["test_cases"]
    atol = float(payload.get("atol", 1e-6))
    max_out = int(payload.get("max_output_bytes", 2048))

    buf = io.StringIO()
    old_stdout = sys.stdout
    sys.stdout = buf
    ns = {"__builtins__": SAFE_BUILTINS}
    tests_passed = 0
    error_type = ""
    tb_tail = ""
    try:
        exec(compile(code, "<candidate>", "exec"), ns, ns)
        fn = ns.get(entry)
        if not callable(fn):
            raise RuntimeError(f"Missing callable entry_point: {entry}")
        for args, expected in cases:
            actual = fn(*args)
            if not _approx_eq(actual, expected, atol):
                raise AssertionError(f"args={args!r} expected={expected!r} got={actual!r}")
            tests_passed += 1
    except Exception as exc:
        error_type = type(exc).__name__
        tb_lines = traceback.format_exc().strip().splitlines()
        tb_tail = "\n".join(tb_lines[-4:])[:400]
    finally:
        sys.stdout = old_stdout

    out_str = buf.getvalue()
    truncated = len(out_str.encode("utf-8", errors="ignore")) > max_out
    res = {
        "passed": (tests_passed == len(cases) and not error_type),
        "tests_passed": tests_passed,
        "tests_total": len(cases),
        "error_type": error_type,
        "traceback_tail": tb_tail,
        "stdout_truncated": truncated,
    }
    sys.stdout.write(json.dumps(res))

if __name__ == "__main__":
    if sys.argv[1:] == ["--ready"]:
        sys.stdout.write("R")
        sys.stdout.flush()
    main()
"""


class _StartupTimeout(subprocess.TimeoutExpired):
    """No candidate bytes were sent to the worker."""


def _execute(payload: str, cwd: str, deadline: float, *, startup_s: float = 10.0):
    """Use separate clocks for starting trusted Python and running the candidate."""
    args = [sys.executable, "-I", "-S", "-c", _CHILD_RUNNER_SCRIPT]
    env = {"PYTHONHASHSEED": "0", "PATH": ""}
    if os.name != "posix":
        # Selectors on Windows cannot wait on anonymous pipes. Retain the
        # conservative combined deadline there.
        return subprocess.run(args, input=payload, text=True, capture_output=True,
                              timeout=deadline, cwd=cwd, env=env)
    with subprocess.Popen([*args, "--ready"], cwd=cwd, env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True) as child:
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(child.stdout, selectors.EVENT_READ)
                if not selector.select(startup_s):
                    raise _StartupTimeout(args, startup_s)
                if os.read(child.stdout.fileno(), 1) != b"R":
                    child.kill()
                    child.communicate()
                    return subprocess.CompletedProcess(args, 1, "", "Worker startup failed")
            # Only now is the input available. The execution budget still includes
            # reading the input, compiling it, running it and collecting the result.
            out, err = child.communicate(input=payload, timeout=deadline)
            return subprocess.CompletedProcess(args, child.returncode, out, err)
        except BaseException:
            child.kill()
            child.communicate()
            raise


class SandboxedPythonCrucible(Order1ModelProtocol):
    """Two-layer defense-in-depth Python execution crucible wrapped for Glion."""

    def __init__(
        self,
        timeout_s: float = 1.2,
        max_output_bytes: int = 2048,
        scanner: Optional[ASTSafetyScanner] = None,
    ) -> None:
        self.timeout_s: float = float(timeout_s)
        self.max_output_bytes: int = int(max_output_bytes)
        self.scanner: ASTSafetyScanner = scanner or ASTSafetyScanner()
        self.total_runs: int = 0
        self.total_passed: int = 0
        self.total_ast_blocked: int = 0
        self.total_timeouts: int = 0
        self.total_runtime_errors: int = 0
        self._capability = ModelCapability(
            model_id="python_sandbox_crucible_b246",
            tier="lightweight",
            metabolic_cost=0.06,
            max_context=4096,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    @staticmethod
    def unwrap_glion_envelope(code: str) -> str:
        s = (code or "").strip()
        while s.startswith("GLION_WRAP(") and s.endswith(")"):
            s = s[len("GLION_WRAP("):-1].strip()
        return s

    def evaluate_candidate(self, code: str, spec: CrucibleTestSpec) -> CrucibleExecutionResult:
        t0 = time.perf_counter()
        self.total_runs += 1
        code = self.unwrap_glion_envelope(code)

        # Layer 1: Static AST scan
        ok, reason = self.scanner.scan(code)
        if not ok:
            self.total_ast_blocked += 1
            return CrucibleExecutionResult(
                task_id=spec.task_id,
                passed=False,
                tests_passed=0,
                tests_total=len(spec.test_cases),
                ast_blocked=True,
                timed_out=False,
                violation_reason=reason,
                error_type="ASTSecurityViolation" if not reason.startswith("syntax_error") else "SyntaxError",
                traceback_tail=reason,
                elapsed_ms=(time.perf_counter() - t0) * 1000.0,
            )

        # Layer 2: Isolated `python3 -I` subprocess
        req_payload = json.dumps(
            {
                "code": code,
                "entry_point": spec.entry_point,
                "test_cases": [[list(args), exp] for args, exp in spec.test_cases],
                "atol": spec.atol,
                "max_output_bytes": self.max_output_bytes,
            }
        )
        with tempfile.TemporaryDirectory(prefix="glion_crucible_") as tmp_cwd:
            try:
                proc = _execute(req_payload, tmp_cwd, self.timeout_s)
            except subprocess.TimeoutExpired as exc:
                startup = isinstance(exc, _StartupTimeout)
                self.total_timeouts += 1
                return CrucibleExecutionResult(
                    task_id=spec.task_id,
                    passed=False,
                    tests_passed=0,
                    tests_total=len(spec.test_cases),
                    ast_blocked=False,
                    timed_out=True,
                    violation_reason="startup_timeout" if startup else "execution_timeout",
                    error_type="StartupTimeout" if startup else "TimeoutExpired",
                    traceback_tail=f"Exceeded {exc.timeout:.2f}s wall-clock limit",
                    elapsed_ms=(time.perf_counter() - t0) * 1000.0,
                )

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        try:
            data = json.loads(proc.stdout.strip())
        except Exception:
            self.total_runtime_errors += 1
            err_tail = (proc.stderr or proc.stdout or "sandbox_crash").strip()[-300:]
            return CrucibleExecutionResult(
                task_id=spec.task_id,
                passed=False,
                tests_passed=0,
                tests_total=len(spec.test_cases),
                error_type="SandboxProcessError",
                traceback_tail=err_tail,
                elapsed_ms=elapsed_ms,
            )

        passed = bool(data.get("passed", False))
        if passed:
            self.total_passed += 1
        else:
            self.total_runtime_errors += 1

        return CrucibleExecutionResult(
            task_id=spec.task_id,
            passed=passed,
            tests_passed=int(data.get("tests_passed", 0)),
            tests_total=int(data.get("tests_total", len(spec.test_cases))),
            ast_blocked=False,
            timed_out=False,
            violation_reason="",
            error_type=str(data.get("error_type", "")),
            traceback_tail=str(data.get("traceback_tail", "")),
            stdout_truncated=bool(data.get("stdout_truncated", False)),
            elapsed_ms=elapsed_ms,
        )

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        """Order-1 interface: scans code string (or executes if `context` carries a `spec`)."""
        ctx = context or {}
        spec = ctx.get("spec")
        if isinstance(spec, CrucibleTestSpec):
            res = self.evaluate_candidate(prompt, spec)
            return ModelOutput(
                payload=f"CRUCIBLE[{'PASS' if res.passed else 'FAIL'}:{res.tests_passed}/{res.tests_total}]",
                confidence=0.98 if res.passed else 0.10,
                latency_ms=res.elapsed_ms,
                metadata={
                    "passed": res.passed,
                    "ast_blocked": res.ast_blocked,
                    "timed_out": res.timed_out,
                    "violation_reason": res.violation_reason,
                    "error_type": res.error_type,
                },
            )
        ok, reason = self.scanner.scan(prompt)
        return ModelOutput(
            payload=f"AST_SCAN[{'OK' if ok else 'BLOCKED'}:{reason}]",
            confidence=0.95 if ok else 0.05,
            latency_ms=0.05,
            metadata={"ast_ok": ok, "reason": reason},
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "timeout_s": self.timeout_s,
            "max_output_bytes": self.max_output_bytes,
            "total_runs": self.total_runs,
            "total_passed": self.total_passed,
            "total_ast_blocked": self.total_ast_blocked,
            "total_timeouts": self.total_timeouts,
            "total_runtime_errors": self.total_runtime_errors,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.timeout_s = float(snap["timeout_s"])
        self.max_output_bytes = int(snap["max_output_bytes"])
        self.total_runs = int(snap["total_runs"])
        self.total_passed = int(snap["total_passed"])
        self.total_ast_blocked = int(snap["total_ast_blocked"])
        self.total_timeouts = int(snap["total_timeouts"])
        self.total_runtime_errors = int(snap["total_runtime_errors"])


def build_glion_python_sandbox_crucible(
    timeout_s: float = 1.2,
    max_output_bytes: int = 2048,
    name: str = "Glion[PythonSandbox-Crucible]",
) -> Tuple[GlionShell, SandboxedPythonCrucible]:
    """Wrap `SandboxedPythonCrucible` in the universal outer `GlionShell` safety membrane."""
    crucible = SandboxedPythonCrucible(timeout_s=timeout_s, max_output_bytes=max_output_bytes)
    shell = GlionShell(crucible)
    shell.canonical_name = name
    return shell, crucible
