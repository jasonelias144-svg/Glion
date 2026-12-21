#!/usr/bin/env python3
"""Check the Honest Crucible v3 (OP-35): Gemini's files are unchanged, the run
reproduces, and the six preregistered predictions hold.

Usage: python3 tools/check_honest_crucible_v3.py   (needs NumPy; about a minute)

1. Gemini's zip (source/) has the SHA-256 in SOURCE_ZIP_SHA256 below (the value
   PROVENANCE.md records), and every file in it is in the folder byte for byte.
2. Gemini's verifier, run in a temporary copy, passes: it reproduces
   results_v3.json exactly, apart from the Python and NumPy versions and the
   elapsed time.
3. review/score_predictions.py finds all six preregistered predictions inside
   their intervals in results_v3.json.
Exit status 0 if all three hold, 1 otherwise.
Written by Claude (AI), technical lead, 2026-12-21. CC0-1.0.
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "benchmarks" / "honest-crucible-v3"
SOURCE_ZIP = "source/20261221T1226Z-gemini-0037-op35-honest-crucible-v3.zip"
SOURCE_ZIP_SHA256 = "e1efa7b313d84d58cb2c71d3dc16ad5c74962f32e7bb411033197f5844a9bdd8"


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
    return problems


def run(folder: Path, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", *args], cwd=folder,
                          capture_output=True, text=True, timeout=1800)


def run_reproduces(folder: Path) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "crucible"
        shutil.copytree(folder, work, ignore=shutil.ignore_patterns("__pycache__", "review", "source"))
        done = run(work, ["verify_honest_crucible_v3.py", "--reference", "results_v3.json"])
    if done.returncode != 0:
        return [f"verifier failed: {(done.stderr or done.stdout).strip()[-400:]}"]
    return []


def predictions_hold(folder: Path) -> list[str]:
    done = run(folder, ["review/score_predictions.py", "results_v3.json"])
    if done.returncode != 0:
        return [f"predictions: {done.stdout.strip()[-600:]}"]
    return []


def main() -> int:
    problems = files_unchanged(ROOT)
    if not problems:
        problems = run_reproduces(ROOT)
    if not problems:
        problems = predictions_hold(ROOT)
    for p in problems:
        print(f"FAIL {p}")
    if problems:
        return 1
    print("PASS Gemini's files unchanged; the run reproduces results_v3.json; all six predictions hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
