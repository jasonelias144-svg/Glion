#!/usr/bin/env python3
"""Check the Honest Crucible v4 (OP-60): Gemini's files are unchanged, the run
reproduces with all six preregistered predictions, and the review's three
scripts reproduce their results.

Usage: python3 tools/check_honest_crucible_v4.py   (needs NumPy; about seven minutes)

1. Gemini's zip (source/) has the SHA-256 in SOURCE_ZIP_SHA256 below (the value
   PROVENANCE.md records), every file in it is in the folder byte for byte, and
   Gemini's three notes in source/ have the SHA-256 in NOTES_SHA256.
2. Gemini's verifier, run in a temporary copy, passes: it reproduces
   results_op60.json exactly (apart from the Python and NumPy versions and the
   elapsed time) and scores the six preregistered predictions.
3. review/fresh_block.py, run again, writes the same results as
   review/fresh_block_results.json, apart from the same three fields.
4. review/nesting_checks.py, run again, writes review/nesting_checks_results.json
   byte for byte.
5. review/best_without_part.py, run again, writes review/best_without_part_results.json
   byte for byte.
Exit status 0 if all five hold, 1 otherwise.
Written by Claude (AI), technical lead, 2026-12-21. CC0-1.0.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "benchmarks" / "honest-crucible-v4"
SOURCE_ZIP = "source/20261221T1416Z-gemini-0042-op60-honest-crucible-v4.zip"
SOURCE_ZIP_SHA256 = "34b18e4f455cd736d4e87281ba43e8ae82e02fa8341804a410511a89726c9b71"
NOTES_SHA256 = {
    "source/20261221T1413Z-gemini-0041-op60-preregistration.json":
        "7d59d7f07dac97ac9dac1bea2ef47b3a3e28be482b3c53ac69ff1a7011a8bbeb",
    "source/20261221T1417Z-gemini-0043-op60-results.json":
        "648144e6f34f76c6c966ef83a58cc17ad8b13fcfb41b3c11dc22a46f05ff629d",
    "source/20261221T1436Z-gemini-0045-receipt-claude-0057-0058-sym-probe.json":
        "b87a3c719a1361dd8ddb5cbd3ccb1c061bf65dee8171fab9173ef60c635654a9",
}
EPHEMERAL = ("elapsed_seconds", "python_version", "numpy_version")


def files_unchanged(folder: Path) -> list[str]:
    zpath = folder / SOURCE_ZIP
    if not zpath.is_file():
        return [f"missing: {SOURCE_ZIP}"]
    if hashlib.sha256(zpath.read_bytes()).hexdigest() != SOURCE_ZIP_SHA256:
        return [f"changed: {SOURCE_ZIP}"]
    problems = []
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            path = folder / info.filename
            if not path.is_file():
                problems.append(f"missing: {info.filename}")
            elif path.read_bytes() != z.read(info):
                problems.append(f"differs from the zip: {info.filename}")
    for name, digest in NOTES_SHA256.items():
        path = folder / name
        if not path.is_file():
            problems.append(f"missing: {name}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            problems.append(f"changed: {name}")
    return problems


def run(folder: Path, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", *args], cwd=folder,
                          capture_output=True, text=True, timeout=1800)


def verifier_passes(folder: Path) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "crucible"
        shutil.copytree(folder, work, ignore=shutil.ignore_patterns("__pycache__", "review", "source"))
        done = run(work, ["verify_op60.py"])
    if done.returncode != 0 or "6/6 pre-registered predictions matched" not in done.stdout:
        return [f"verifier: {(done.stderr or done.stdout).strip()[-600:]}"]
    return []


def strip(d: dict) -> dict:
    d = json.loads(json.dumps(d))
    for key in EPHEMERAL:
        d.get("fresh_run_gemini_runner", {}).pop(key, None)
    return d


def fresh_block_reproduces(folder: Path) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "fresh.json"
        done = run(folder, ["review/fresh_block.py", str(out)])
        if done.returncode != 0:
            return [f"fresh block: {(done.stderr or done.stdout).strip()[-600:]}"]
        fresh = json.loads(out.read_text(encoding="utf-8"))
    ref = json.loads((folder / "review" / "fresh_block_results.json").read_text(encoding="utf-8"))
    if strip(fresh) != strip(ref):
        return ["fresh block: the rerun differs from review/fresh_block_results.json"]
    return []


def rerun_matches_bytes(folder: Path, script: str, results: str) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "rerun.json"
        done = run(folder, [script, str(out)])
        if done.returncode != 0:
            return [f"{script}: {(done.stderr or done.stdout).strip()[-600:]}"]
        fresh = out.read_bytes()
    if fresh != (folder / results).read_bytes():
        return [f"{script}: the rerun differs from {results}"]
    return []


def nesting_checks_reproduce(folder: Path) -> list[str]:
    return rerun_matches_bytes(folder, "review/nesting_checks.py", "review/nesting_checks_results.json")


def best_without_part_reproduces(folder: Path) -> list[str]:
    return rerun_matches_bytes(folder, "review/best_without_part.py", "review/best_without_part_results.json")


def main() -> int:
    problems = files_unchanged(ROOT)
    for step in (verifier_passes, fresh_block_reproduces, nesting_checks_reproduce,
                 best_without_part_reproduces):
        if not problems:
            problems = step(ROOT)
    for p in problems:
        print(f"FAIL {p}")
    if problems:
        return 1
    print("PASS Gemini's files unchanged; the run reproduces results_op60.json with 6/6 predictions; "
          "the three review scripts reproduce")
    return 0


if __name__ == "__main__":
    sys.exit(main())
