#!/usr/bin/env python3
"""Check the Honest Crucible v4 (OP-60): Gemini's files are unchanged, the run
reproduces with all six preregistered predictions, and the review's fresh-block
results reproduce.

Usage: python3 tools/check_honest_crucible_v4.py   (needs NumPy; about six minutes)

1. Gemini's zip (source/) has the SHA-256 in SOURCE_ZIP_SHA256 below (the value
   PROVENANCE.md records), and every file in it is in the folder byte for byte.
2. Gemini's verifier, run in a temporary copy, passes: it reproduces
   results_op60.json exactly (apart from the Python and NumPy versions and the
   elapsed time) and scores the six preregistered predictions.
3. review/fresh_block.py, run again, writes the same results as
   review/fresh_block_results.json, apart from the same three fields.
Exit status 0 if all three hold, 1 otherwise.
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


def main() -> int:
    problems = files_unchanged(ROOT)
    for step in (verifier_passes, fresh_block_reproduces):
        if not problems:
            problems = step(ROOT)
    for p in problems:
        print(f"FAIL {p}")
    if problems:
        return 1
    print("PASS Gemini's files unchanged; the run reproduces results_op60.json with 6/6 predictions; "
          "the fresh-block review reproduces")
    return 0


if __name__ == "__main__":
    sys.exit(main())
