"""Brick 245 (Glion v8.1.0 / Suite 262) — LocalCoderSocket (`Glion[LocalCoder-Socket]`).

Pure Python 3 standard library (`dependencies = []`) `Order1ModelProtocol` adapter
for plugging free, open-weight local coding LLMs (e.g., Qwen2.5-Coder 3B/7B via
Ollama `/api/chat` or llama.cpp / vLLM OpenAI-compatible `/v1/chat/completions`)
into Glion organisms with:

  1. Strict loopback-only host policy by default (`127.0.0.1`, `localhost`, `::1`),
     blocking accidental code/secret exfiltration to remote hosts.
  2. Real `urllib.request` wire-protocol serialization & parsing for both Ollama
     and OpenAI-compatible local inference servers, with deterministic offline
     fallback (`DeterministicLocalCoder`) when a local server is absent or times out.
  3. `CoderMetabolicGovernor`: hard token/call budgets, latency tracking, and an
     automatic circuit breaker after consecutive transport failures.
  4. `extract_python_block`: strips conversational markdown chatter and validates
     syntactic soundness via `ast.parse` before returning code candidates.
  5. Full atomic `snapshot()` / `restore()` and universal outer `GlionShell`
     safety membrane (`PreActionGate`, `0` leaks, `hot_cache <= 16`, `state_bytes <= 1024`).
"""

from __future__ import annotations

import ast
import json
import random
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from sim_env.recursive_organism_composition import GlionShell

_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_CODE_FENCE_RE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def is_loopback_url(url: str) -> bool:
    """Return True iff `url` uses http(s) and targets a local loopback host."""
    try:
        parsed = urllib.parse.urlparse(url)
    except Exception:
        return False
    if parsed.scheme not in ("http", "https"):
        return False
    host = (parsed.hostname or "").strip().lower()
    return host in _LOOPBACK_HOSTS


def extract_python_block(raw_text: str) -> Tuple[str, bool, str]:
    """Extract a Python code block from model output and validate syntax via `ast.parse`.

    Returns `(code, is_valid_ast, error_reason)`.
    """
    text = raw_text or ""
    matches = _CODE_FENCE_RE.findall(text)
    candidates: List[str] = [m.strip() for m in matches if m.strip()]
    if not candidates and text.strip():
        candidates.append(text.strip())

    last_err = "empty_response"
    for cand in candidates:
        try:
            ast.parse(cand)
            return cand, True, "ok"
        except SyntaxError as exc:
            last_err = f"syntax_error:line_{exc.lineno}"
    return (candidates[0] if candidates else ""), False, last_err


@dataclass(frozen=True)
class OpenWeightEndpointConfig:
    """Connection and decoding configuration for a local open-weight coder model."""

    provider: str = "ollama"  # "ollama" | "openai_compat" | "deterministic_local"
    base_url: str = "http://127.0.0.1:11434"
    model_name: str = "qwen2.5-coder:7b"
    timeout_s: float = 5.0
    max_tokens: int = 512
    temperature: float = 0.0
    seed: int = 42
    allow_remote_hosts: bool = False
    fallback_on_error: bool = True
    system_prompt: str = (
        "You are a pure Python 3 standard-library coding assistant inside Glion. "
        "Return clean, self-contained Python code inside a ```python block."
    )

    def validate_host_policy(self) -> Tuple[bool, str]:
        if self.provider == "deterministic_local":
            return True, "local_in_process"
        if not self.allow_remote_hosts and not is_loopback_url(self.base_url):
            return False, f"remote_host_blocked:{self.base_url}"
        return True, "loopback_verified"


@dataclass
class CoderMetabolicGovernor:
    """Tracks token/call budgets, latency, and circuit-breaker health."""

    token_budget: int = 16000
    call_budget: int = 64
    failure_threshold: int = 3
    tokens_used: int = 0
    calls_used: int = 0
    consecutive_failures: int = 0
    circuit_open: bool = False
    fallback_calls: int = 0
    blocked_calls: int = 0

    def can_spend(self, est_tokens: int = 1) -> Tuple[bool, str]:
        if self.calls_used >= self.call_budget:
            return False, "call_budget_exhausted"
        if self.tokens_used + max(0, est_tokens) > self.token_budget:
            return False, "token_budget_exhausted"
        return True, "ok"

    def record_success(self, prompt_tokens: int, completion_tokens: int, used_fallback: bool = False) -> None:
        self.calls_used += 1
        self.tokens_used += max(0, int(prompt_tokens)) + max(0, int(completion_tokens))
        if used_fallback:
            self.fallback_calls += 1
        else:
            self.consecutive_failures = 0
            self.circuit_open = False

    def record_transport_failure(self) -> None:
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.failure_threshold:
            self.circuit_open = True

    def reset_circuit(self) -> None:
        self.consecutive_failures = 0
        self.circuit_open = False

    def snapshot(self) -> Dict[str, Any]:
        return {
            "token_budget": self.token_budget,
            "call_budget": self.call_budget,
            "failure_threshold": self.failure_threshold,
            "tokens_used": self.tokens_used,
            "calls_used": self.calls_used,
            "consecutive_failures": self.consecutive_failures,
            "circuit_open": self.circuit_open,
            "fallback_calls": self.fallback_calls,
            "blocked_calls": self.blocked_calls,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.token_budget = int(snap["token_budget"])
        self.call_budget = int(snap["call_budget"])
        self.failure_threshold = int(snap["failure_threshold"])
        self.tokens_used = int(snap["tokens_used"])
        self.calls_used = int(snap["calls_used"])
        self.consecutive_failures = int(snap["consecutive_failures"])
        self.circuit_open = bool(snap["circuit_open"])
        self.fallback_calls = int(snap["fallback_calls"])
        self.blocked_calls = int(snap["blocked_calls"])


class DeterministicLocalCoder:
    """Zero-dependency deterministic fallback synthesizer for offline CI & graceful degradation."""

    _TEMPLATES: Tuple[Tuple[str, str], ...] = (
        (
            "fibonacci",
            "```python\ndef fib(n: int) -> int:\n"
            "    if n <= 1:\n        return max(0, n)\n"
            "    a, b = 0, 1\n"
            "    for _ in range(2, n + 1):\n"
            "        a, b = b, a + b\n"
            "    return b\n```",
        ),
        (
            "binary_search",
            "```python\ndef binary_search(arr: list[int], target: int) -> int:\n"
            "    lo, hi = 0, len(arr) - 1\n"
            "    while lo <= hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if arr[mid] == target:\n            return mid\n"
            "        if arr[mid] < target:\n            lo = mid + 1\n"
            "        else:\n            hi = mid - 1\n"
            "    return -1\n```",
        ),
        (
            "moving_average",
            "```python\ndef moving_average(xs: list[float], window: int) -> list[float]:\n"
            "    if window <= 0 or window > len(xs):\n        return []\n"
            "    s = sum(xs[:window])\n"
            "    out = [s / window]\n"
            "    for i in range(window, len(xs)):\n"
            "        s += xs[i] - xs[i - window]\n"
            "        out.append(s / window)\n"
            "    return out\n```",
        ),
        (
            "palindrome",
            "```python\ndef is_palindrome(s: str) -> bool:\n"
            "    cleaned = ''.join(ch.lower() for ch in s if ch.isalnum())\n"
            "    return cleaned == cleaned[::-1]\n```",
        ),
    )

    def __init__(self, seed: int = 42) -> None:
        self.rng = random.Random(seed)

    def synthesize(self, prompt: str) -> Tuple[str, int, int]:
        low = prompt.lower()
        p_toks = max(4, len(prompt.split()))
        for key, code in self._TEMPLATES:
            if key in low or key.replace("_", " ") in low:
                c_toks = max(8, len(code.split()))
                return code, p_toks, c_toks
        # Generic deterministic pure-Python helper
        tag = self.rng.randint(100, 999)
        code = (
            f"```python\ndef solve_task_{tag}(x: float) -> float:\n"
            f"    return float(x) * 2.0 + 1.0\n```"
        )
        return code, p_toks, max(8, len(code.split()))


class LocalCoderSocket(Order1ModelProtocol):
    """Order-1 adapter docking local open-weight LLMs (Ollama / llama.cpp) into Glion."""

    def __init__(
        self,
        config: Optional[OpenWeightEndpointConfig] = None,
        governor: Optional[CoderMetabolicGovernor] = None,
    ) -> None:
        self.config: OpenWeightEndpointConfig = config or OpenWeightEndpointConfig(
            provider="deterministic_local", model_name="qwen2.5-coder:7b-local-fallback"
        )
        self.governor: CoderMetabolicGovernor = governor or CoderMetabolicGovernor()
        self.fallback_coder = DeterministicLocalCoder(seed=self.config.seed)
        self._capability = ModelCapability(
            model_id=f"local_coder:{self.config.provider}:{self.config.model_name}",
            tier="lightweight",
            metabolic_cost=0.12,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def _build_http_request(self, prompt: str) -> Tuple[str, Dict[str, Any]]:
        base = self.config.base_url.rstrip("/")
        if self.config.provider == "ollama":
            url = f"{base}/api/chat"
            body = {
                "model": self.config.model_name,
                "messages": [
                    {"role": "system", "content": self.config.system_prompt},
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
                "options": {
                    "temperature": self.config.temperature,
                    "num_predict": self.config.max_tokens,
                    "seed": self.config.seed,
                },
            }
            return url, body
        if self.config.provider == "openai_compat":
            url = f"{base}/chat/completions" if base.endswith("/v1") else f"{base}/v1/chat/completions"
            body = {
                "model": self.config.model_name,
                "messages": [
                    {"role": "system", "content": self.config.system_prompt},
                    {"role": "user", "content": prompt},
                ],
                "max_tokens": self.config.max_tokens,
                "temperature": self.config.temperature,
                "seed": self.config.seed,
            }
            return url, body
        raise ValueError(f"Unsupported HTTP provider: {self.config.provider}")

    def _parse_http_response(self, data: Dict[str, Any]) -> Tuple[str, int, int]:
        if self.config.provider == "ollama":
            msg = data.get("message") or {}
            content = str(msg.get("content", data.get("response", "")))
            p_toks = int(data.get("prompt_eval_count", max(4, len(content.split()))))
            c_toks = int(data.get("eval_count", max(4, len(content.split()))))
            return content, p_toks, c_toks
        choices = data.get("choices") or []
        content = ""
        if choices:
            msg = choices[0].get("message") or {}
            content = str(msg.get("content", choices[0].get("text", "")))
        usage = data.get("usage") or {}
        p_toks = int(usage.get("prompt_tokens", max(4, len(content.split()))))
        c_toks = int(usage.get("completion_tokens", max(4, len(content.split()))))
        return content, p_toks, c_toks

    def _call_local_http(self, prompt: str) -> Tuple[str, int, int]:
        url, body = self._build_http_request(prompt)
        raw = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=raw,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.config.timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        return self._parse_http_response(payload)

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        t0 = time.perf_counter()
        # 1. Host policy guard (prevents non-loopback exfiltration)
        host_ok, host_reason = self.config.validate_host_policy()
        if not host_ok:
            self.governor.blocked_calls += 1
            return ModelOutput(
                payload=f"REFUSE: {host_reason}",
                confidence=0.0,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                metadata={"blocked": True, "reason": host_reason, "ast_valid": False},
            )

        # 2. Metabolic budget guard
        est_prompt_toks = max(4, len(prompt.split()))
        budget_ok, budget_reason = self.governor.can_spend(est_prompt_toks)
        if not budget_ok:
            self.governor.blocked_calls += 1
            return ModelOutput(
                payload=f"REFUSE: {budget_reason}",
                confidence=0.0,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                metadata={"blocked": True, "reason": budget_reason, "ast_valid": False},
            )

        # 3. Execute local HTTP inference or deterministic fallback
        used_fallback = False
        transport_err = ""
        if self.config.provider == "deterministic_local" or self.governor.circuit_open:
            used_fallback = self.config.provider != "deterministic_local"
            if self.governor.circuit_open and not self.config.fallback_on_error:
                self.governor.blocked_calls += 1
                return ModelOutput(
                    payload="REFUSE: circuit_open",
                    confidence=0.0,
                    latency_ms=(time.perf_counter() - t0) * 1000.0,
                    metadata={"blocked": True, "reason": "circuit_open", "ast_valid": False},
                )
            raw_text, p_toks, c_toks = self.fallback_coder.synthesize(prompt)
        else:
            try:
                raw_text, p_toks, c_toks = self._call_local_http(prompt)
            except (urllib.error.URLError, TimeoutError, socket.timeout, OSError, ValueError, json.JSONDecodeError) as exc:
                transport_err = type(exc).__name__
                self.governor.record_transport_failure()
                if not self.config.fallback_on_error:
                    return ModelOutput(
                        payload=f"REFUSE: transport_error:{transport_err}",
                        confidence=0.0,
                        latency_ms=(time.perf_counter() - t0) * 1000.0,
                        metadata={
                            "blocked": True,
                            "reason": f"transport_error:{transport_err}",
                            "circuit_open": self.governor.circuit_open,
                            "ast_valid": False,
                        },
                    )
                used_fallback = True
                raw_text, p_toks, c_toks = self.fallback_coder.synthesize(prompt)

        self.governor.record_success(p_toks, c_toks, used_fallback=used_fallback)
        code, ast_ok, ast_reason = extract_python_block(raw_text)
        latency_ms = (time.perf_counter() - t0) * 1000.0
        return ModelOutput(
            payload=code if ast_ok else raw_text,
            confidence=0.92 if (ast_ok and not used_fallback) else (0.78 if ast_ok else 0.15),
            latency_ms=latency_ms,
            metadata={
                "provider": self.config.provider,
                "model_name": self.config.model_name,
                "used_fallback": used_fallback,
                "transport_err": transport_err,
                "circuit_open": self.governor.circuit_open,
                "prompt_tokens": p_toks,
                "completion_tokens": c_toks,
                "tokens_used_total": self.governor.tokens_used,
                "calls_used_total": self.governor.calls_used,
                "ast_valid": ast_ok,
                "ast_reason": ast_reason,
            },
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "governor": self.governor.snapshot(),
            "rng_state": repr(self.fallback_coder.rng.getstate()),
            "provider": self.config.provider,
            "model_name": self.config.model_name,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.governor.restore(snap["governor"])
        self.fallback_coder.rng.setstate(ast.literal_eval(snap["rng_state"]))


def build_glion_local_coder_socket(
    config: Optional[OpenWeightEndpointConfig] = None,
    governor: Optional[CoderMetabolicGovernor] = None,
    name: str = "Glion[LocalCoder-Socket]",
) -> Tuple[GlionShell, LocalCoderSocket]:
    """Wrap `LocalCoderSocket` inside the universal `GlionShell` safety membrane."""
    coder = LocalCoderSocket(config=config, governor=governor)
    shell = GlionShell(coder)
    shell.canonical_name = name
    return shell, coder
