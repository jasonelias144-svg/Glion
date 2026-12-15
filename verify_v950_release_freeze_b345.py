#!/usr/bin/env python3
"""Suite 362 (Brick 345). Verify Cycle 8 in scratch and print a redacted JSON receipt.

The stored fingerprints cover records only. Never regenerate historical release
notes or infer current successes from the old gate booleans. Run reviewed code
in an isolated offline environment. A temporary directory is not a sandbox.
"""

from __future__ import annotations

import argparse
import configparser
import contextlib
import hashlib
import json
import runpy
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
PREV_FREEZE_SHA256 = "e48a27d8006d5300"
EXPECTED_CHAIN = [
    ("BLOCK-101", "docs/BLOCK101_PROVENANCE_REGISTRY_b341.json", "159395feaa956130", "fcc9ccaabb09afa3"),
    ("BLOCK-102", "docs/BLOCK102_STRANGERS_PROTOCOL_b342.json", "fcc9ccaabb09afa3", "a3687764126ec8a4"),
    ("BLOCK-103", "docs/BLOCK103_SERENDIPITY_GATE_b343.json", "a3687764126ec8a4", "feafbeff6a121fb2"),
    ("BLOCK-104", "docs/BLOCK104_CRYSTAL_RESONANCE_b344.json", "feafbeff6a121fb2", "708e3d3bf68167c4"),
]
CYCLE8_VERIFIERS = [
    "verify_v950_cycle8_first_contact_b340.py",
    "verify_v950_architects_block101_b341.py",
    "verify_v950_architects_block102_b342.py",
    "verify_v950_architects_block103_b343.py",
    "verify_v950_architects_block104_b344.py",
]
CYCLE8_TESTS = [
    "tests/test_cycle8_first_contact_b340.py",
    "tests/test_architects_block101_b341.py",
    "tests/test_architects_block102_b342.py",
    "tests/test_architects_block103_b343.py",
    "tests/test_architects_block104_b344.py",
]


TEST_COUNTS = (4, 3, 3, 3, 3)
VERIFIER_COUNTS = (8, 7, 7, 7, 7)
GIFT = ("README_FIRST.txt", "tidal_prism_instrument.py", "INTENTIONS_SEALED.md")
CHARTER = "docs/CONSENSUS_BLOCKS_Q1_Q4_b340.json"
QUESTIONS = "docs/UNSUCCESSFUL_EXPERIMENTS_AND_OPEN_QUESTIONS_b340.md"
DELIBERATION = "docs/FIRST_CONTACT_DELIBERATION_b340.json"
# Pinned logical contents from the four supplied databases on CPython 3.11.
# The archive stores repeated table names in different databases.
SQLITE_PINS = {
    "block102_strangers_protocol_b342.sqlite3": {
        "community_lessons": (160, "c2b2af0a1efe0c8523ad3323687799451c886251bacbdc6366084fb1d98d9465"),
        "marginal_priors": (80, "4dee5dfb92e32236bf09f1061b88c4f1e89c687ead6b66ffb7e22dbdb6d8a8b1"),
    },
    "block104_crystal_resonance_b344.sqlite3": {
        "crystal_formations": (60, "252fa1c0ed21e142c5d6cde46b7ed96ad18450698db5a08ec0517c13d114478f"),
    },
    "provenance_ledger_b341.sqlite3": {
        "provenance_chain": (25, "57a2371856883e2deda1ccdfb4b9303a8b8433ffcf2e440b8905832a7d48e0f3"),
    },
    "strangers_lesson_b340.sqlite3": {
        "community_lessons": (70, "cf6f560983aec14d9f449d0ccfaf5ec3faeb84cc3540d12efde5bc3bcfa04ab3"),
        "marginal_priors": (40, "1048d7f52944bcd4a2c63bbe3020b49bf7960eb31ae9f37037073c9f0fa05184"),
    },
}
DATABASES = tuple(SQLITE_PINS)


def _database_matches(path: Path, expected: dict) -> bool:
    """Verify columns, counts and exact content, independent of file packing and row order."""
    with contextlib.closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            return False
        names = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if names != set(expected):
            return False
        for table, (count, digest) in expected.items():
            cursor = db.execute('SELECT * FROM "' + table.replace('"', '""') + '"')
            cols = [entry[0] for entry in cursor.description]
            data = cursor.fetchmany(count + 1)
            if len(data) != count:
                return False
            raw = json.dumps([cols, sorted(data)], separators=(",", ":"), allow_nan=False).encode()
            if hashlib.sha256(raw).hexdigest() != digest:
                return False
    return True


def _metadata_ok(root: Path) -> bool:
    try:
        text = (root / "pyproject.toml").read_text(encoding="utf-8")
        try:
            import tomllib
        except ImportError:  # Python 3.10, only the simple declarations used here
            config = configparser.ConfigParser(interpolation=None)
            config.read_string(text)
            project = config["project"]
            return project["version"] == '"9.5.0"' and project["dependencies"] == "[]"
        project = tomllib.loads(text)["project"]
        return project["version"] == "9.5.0" and project["dependencies"] == []
    except (OSError, ValueError, KeyError, TypeError, configparser.Error):
        return False


def _read(path: Path) -> dict:
    data = json.loads(path.read_bytes())
    if not isinstance(data, dict):
        raise ValueError("record must be an object")
    return data


def _digest(data: dict, *, compact: bool = False) -> str:
    # v9.4 alone used compact separators. All these fingerprints are 64-bit prefixes.
    encoded = json.dumps(data, sort_keys=True, allow_nan=False,
                         separators=(",", ":") if compact else None)
    return hashlib.sha256(encoded.encode()).hexdigest()[:16]


def _block(path: Path, number: int, head: str) -> dict:
    record = _read(path)
    bench = record.pop("benchmark_sha256")
    registry = {key: record[key] for key in
                ("prev_registry_sha256", "block_id", "block_code", "block_name", "q_blocks_live")}
    registry["active_blocks"] = number
    rows = record["per_seed"]
    if number == 101:
        registry["seed_heads"] = [r["chain_head_sha256"] for r in rows]
    elif number == 102:
        registry["gen2_gains"] = [r["gen2_ratchet_gain"] for r in rows]
    elif number == 103:
        registry["sweep_means"] = record["sweep_means"]
    else:
        registry["open_steps"] = [r["passage_open_step"] for r in rows]
    after = _digest(registry)
    block, _, previous, expected = EXPECTED_CHAIN[number - 101]
    if not (
        record["block_id"] == block
        and record["base_blocks"] == number - 1
        and record["active_blocks_after_deploy"] == number
        and record["q_blocks_live"] == number - 100
        and record["prev_registry_sha256"] == head == previous
        and record["new_registry_sha256"] == after == expected
        and bench == _digest(record)
    ):
        raise ValueError("invalid block or fingerprint")
    return dict(block_id=block, prev_sha=head, new_sha=after, bench_sha=bench, ok=True)


def _records(root: Path, scratch: Path) -> dict:
    """Check source before trusting any generated records. Exclude the old gate flags."""
    result = dict(parent=False, stored_chain=False, freeze=False, replay_matches=False)
    try:
        parent = _read(root / "docs/RELEASE_FREEZE_v940_b339.json")
        seal = parent.pop("freeze_sha256")
        head = parent["final_registry_sha256"]
        result["parent"] = (seal == PREV_FREEZE_SHA256 == _digest(parent, compact=True)
                            and head == EXPECTED_CHAIN[0][2] and parent["active_blocks"] == 100)
        chain = []
        for number, (_, rel, _, _) in enumerate(EXPECTED_CHAIN, 101):
            chain.append(_block(root / rel, number, head))
            head = chain[-1]["new_sha"]
        result["stored_chain"] = True
        freeze = _read(root / "docs/RELEASE_FREEZE_v950_b345.json")["freeze"]
        seal = freeze.pop("freeze_sha256")
        result["freeze"] = (
            result["parent"] and freeze["prev_freeze_sha256"] == PREV_FREEZE_SHA256
            and freeze["version"] == "9.5.0" and freeze["brick"] == 345 and freeze["suite"] == 362
            and freeze["active_blocks"] == 104 and freeze["final_registry_sha256"] == head
            and freeze["series_live"] == "j/k/l/m/n/o/p/q = 4/4 (32/32)"
            and all(type(freeze["counts"][k]) is int and freeze["counts"][k] > 0
                    for k in ("python_files", "verifiers", "test_modules"))
            and freeze["chain"] == chain and seal == _digest(freeze)
        )
        if result["freeze"]:
            result["stored_freeze_sha256"] = seal
        result["replay_matches"] = all(
            _block(scratch / rel, i, previous) == chain[i - 101]
            for i, (_, rel, previous, _) in enumerate(EXPECTED_CHAIN, 101)
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass  # Missing or malformed records leave the affected checks false.
    return result


def _gift_clean(root: Path) -> bool:
    gift = root / "gift_for_a_stranger"
    state = gift / ".chamber_state.json"
    return all((gift / f).is_file() for f in GIFT) and not (state.exists() or state.is_symlink())


def _generated_docs_ok(root: Path) -> bool:
    try:
        if not ((root / QUESTIONS).is_file() and _read(root / DELIBERATION) and _read(root / CHARTER)):
            return False
        for name, expected in SQLITE_PINS.items():
            if not _database_matches(root / "docs" / name, expected):
                return False
    except (OSError, ValueError, TypeError, sqlite3.Error):
        return False
    return True


def _stage(root: Path, scratch: Path, synthetic: bool) -> str:
    """Bring only project code and required inputs. Do not copy prior generated results."""
    inputs = [*CYCLE8_VERIFIERS, *CYCLE8_TESTS, "tests/__init__.py", QUESTIONS]
    inputs.extend("gift_for_a_stranger/" + name for name in GIFT)
    for package in root.glob("*/__init__.py"):
        if package.parent.name not in {"tests", "tools", "public_library"}:
            inputs.extend(str(p.relative_to(root)) for p in package.parent.rglob("*.py"))
    for rel in inputs:
        src = root / rel
        if src.is_file() and src.resolve().is_relative_to(root):
            (scratch / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, scratch / rel)
    helper = runpy.run_path(str(root / "tools/glion_fixtures.py"))
    if synthetic:
        helper["prepare_cycle8"](scratch)
        return "synthetic"
    library = root / "public_library"
    files = [library / name for name in helper["CYCLE8_RECORDS"]]
    if (len(files) != 2 or library.is_symlink()
            or not all(p.is_file() and not p.is_symlink() and p.stat().st_size for p in files)):
        return "missing"
    target = scratch / "public_library"
    target.mkdir()
    for path in files:
        shutil.copyfile(path, target / path.name)
    if all((target / path.name).read_bytes() == helper["CYCLE8_RECORDS"][path.name] for path in files):
        return "synthetic"
    return "local-unverified"


class _Result(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.passed = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(test.id())


def _test_receipt() -> dict:
    """Run only in the isolated child. Count actual successes, excluding loader errors and skips."""
    sys.path.insert(0, str(Path.cwd()))
    suites = {}
    for rel in CYCLE8_TESTS:
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromName(rel[:-3].replace("/", "."))
        result = _Result()
        if not loader.errors:
            suite.run(result)
        suites[rel] = dict(ran=result.testsRun, passed=len(result.passed),
                           load_errors=len(loader.errors), errors=len(result.errors),
                           failures=len(result.failures), skipped=len(result.skipped),
                           expected_failures=len(result.expectedFailures),
                           unexpected_successes=len(result.unexpectedSuccesses))
    return suites


def _test_summary(rows: dict, error: str = "") -> dict:
    """Accept only the expected integer counters. Never relay child output."""
    issues = {"load_errors", "errors", "failures", "skipped", "expected_failures", "unexpected_successes"}
    if (error or set(rows) != set(CYCLE8_TESTS)
            or any(not isinstance(row, dict) or set(row) != issues | {"ran", "passed"}
                   or any(type(v) is not int or v < 0 for v in row.values())
                   for row in rows.values())):
        return dict(expected=sum(TEST_COUNTS), ran=None, passed=None, ok=False,
                    error=error or "invalid test receipt")
    suites = {}
    for rel, expected in zip(CYCLE8_TESTS, TEST_COUNTS, strict=True):
        row = rows[rel]
        ok = row["ran"] == row["passed"] == expected and not any(row[k] for k in issues)
        suites[rel] = dict(row, expected=expected, ok=ok)
    return dict(expected=sum(TEST_COUNTS), ran=sum(r["ran"] for r in rows.values()),
                passed=sum(r["passed"] for r in rows.values()), suites=suites,
                ok=all(r["ok"] for r in suites.values()))


def _child(scratch: Path, *args: str) -> tuple[dict, str]:
    try:
        p = subprocess.run([sys.executable, "-I", "-B", *args], cwd=scratch,
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
        if p.returncode:
            for reason in ("ModuleNotFoundError", "ImportError", "FileNotFoundError"):
                if reason.encode() + b":" in p.stderr:
                    return {}, reason
            return {}, f"exit {p.returncode}"
        data = json.loads(p.stdout)
        if isinstance(data, dict):
            return data, ""
    except subprocess.TimeoutExpired:
        return {}, "timeout"
    except OSError:
        return {}, "cannot start"
    except ValueError:
        pass
    return {}, "invalid receipt"


def _verify(scratch: Path, name: str, expected: int) -> dict:
    receipt, error = _child(scratch, name)
    flags = receipt.get("gates")
    ok = (isinstance(flags, dict) and len(flags) == expected
          and all(v is True for v in flags.values())
          and receipt.get("passed") == receipt.get("total") == expected)
    return dict(ok=ok, status="passed" if ok else error or "incomplete gates")


def check(root: Path, *, synthetic: bool = False) -> dict:
    root = root.resolve()
    with tempfile.TemporaryDirectory(prefix="glion-v950-") as tmp:
        scratch = Path(tmp)
        mode = _stage(root, scratch, synthetic)
        verifiers = {}
        for name, count in zip(CYCLE8_VERIFIERS, VERIFIER_COUNTS, strict=True):
            verifiers[name] = _verify(scratch, name, count)
            if name == CYCLE8_VERIFIERS[0]:
                generated_charter = (scratch / CHARTER).is_file()
                # A blocked B340 must not mask unrelated B341–344 results.
                if not generated_charter and (root / CHARTER).is_file():
                    (scratch / CHARTER).parent.mkdir(exist_ok=True)
                    shutil.copyfile(root / CHARTER, scratch / CHARTER)
        # Inspect fresh output before tests get a chance to create or replace any of it.
        records = _records(root, scratch)
        docs_ok = generated_charter and _generated_docs_ok(scratch)
        rows, error = _child(
            scratch, "-c",
            "import json,runpy,sys; code=runpy.run_path(sys.argv[1]); "
            "print(json.dumps(code['_test_receipt']()))", str(Path(__file__).resolve()),
        )
        tests = _test_summary(rows, error)
        gates = {
            "G1_pyproject_v950_zero_deps": _metadata_ok(root),
            "G2_all_5_cycle8_verifiers_pass": mode != "missing" and all(v["ok"] for v in verifiers.values()),
            "G3_all_16_cycle8_unit_tests_pass": tests["ok"] and tests["passed"] == 16,
            "G4_registry_chain_100_to_104_intact": (
                records["parent"] and records["stored_chain"] and records["replay_matches"]
            ),
            "G5_gift_for_a_stranger_present_and_clean": _gift_clean(root) and _gift_clean(scratch),
            "G6_cycle8_docs_and_sqlite_dbs_present": docs_ok,
            "G7_freeze_chain_sealed": records["freeze"],
        }
    status = "passed" if all(gates.values()) else "blocked" if mode == "missing" else "failed"
    return dict(scope="Cycle 8 replay only", status=status, library_inputs=mode,
                notes=["Historical gate flags are outside the stored fingerprint.",
                       "No claim of historical input identity, handoff archive verification or live activity."],
                gates=gates, passed=sum(gates.values()), total=len(gates),
                verifiers=verifiers, verifiers_passed=sum(v["ok"] for v in verifiers.values()),
                tests=tests, records=records,
                verified_sqlite_rows=435 if docs_ok else None)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic-fixtures", action="store_true",
                        help="Use two synthetic B340 inputs only in the disposable copy.")
    args = parser.parse_args()
    try:
        report = check(REPO_ROOT, synthetic=args.synthetic_fixtures)
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(json.dumps(dict(status="blocked", error=type(exc).__name__)))
        return 1
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
