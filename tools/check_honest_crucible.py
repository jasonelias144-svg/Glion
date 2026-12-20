#!/usr/bin/env python3
"""Check the Honest Crucible: Gemini's files are unchanged and the run reproduces.

Usage: python3 tools/check_honest_crucible.py   (needs NumPy; about two minutes)

1. Gemini's zip (source/) has the SHA-256 in SOURCE_ZIP_SHA256 below (the same
   value PROVENANCE.md records), every file
   in it is in the folder byte for byte, and every file listed in
   GEMINI_FILES.sha256 has its recorded SHA-256.
2. The verifier, run in a temporary copy, gives the committed results.json
   exactly, apart from the Python and NumPy version strings.
Exit status 0 if both hold, 1 otherwise.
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

ROOT = Path(__file__).resolve().parent.parent / "benchmarks" / "honest-crucible"
VERSION_KEYS = ("python", "numpy")
SOURCE_ZIP = "source/20261220T1927Z-gemini-0003-honest-crucible.zip"
SOURCE_ZIP_SHA256 = "fbd614205fd68a425ee750f0b519c17361aab19986536f803f6d28273da597e2"


def files_unchanged(folder: Path) -> list[str]:
    problems = []
    zpath = folder / SOURCE_ZIP
    if not zpath.is_file():
        return [f"missing: {SOURCE_ZIP}"]
    if hashlib.sha256(zpath.read_bytes()).hexdigest() != SOURCE_ZIP_SHA256:
        return [f"changed: {SOURCE_ZIP}"]
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            path = folder / info.filename
            if not path.is_file():
                problems.append(f"missing: {info.filename}")
            elif path.read_bytes() != z.read(info):
                problems.append(f"differs from the zip: {info.filename}")
    for line in (folder / "GEMINI_FILES.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        path = folder / name.removeprefix("./")
        if not path.is_file():
            problems.append(f"missing: {name}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            problems.append(f"changed: {name}")
    return problems


def comparable(results: dict) -> dict:
    copy = json.loads(json.dumps(results))
    for key in VERSION_KEYS:
        copy["environment"].pop(key, None)
    return copy


def run_matches(folder: Path) -> list[str]:
    expected = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "crucible"
        shutil.copytree(folder, work, ignore=shutil.ignore_patterns("__pycache__", "review", "source"))
        (work / "results.json").unlink()
        done = subprocess.run([sys.executable, "verify_honest_crucible.py"], cwd=work,
                              capture_output=True, text=True, timeout=1800)
        if done.returncode != 0:
            return [f"verifier failed: {done.stderr.strip()[-400:]}"]
        produced = json.loads((work / "results.json").read_text(encoding="utf-8"))
    if comparable(produced) != comparable(expected):
        return ["results differ from the committed results.json"]
    return []


def main() -> int:
    problems = files_unchanged(ROOT)
    if not problems:
        problems = run_matches(ROOT)
    for p in problems:
        print(f"FAIL {p}")
    if problems:
        return 1
    print("PASS Gemini's files unchanged; the run reproduces results.json (version strings aside)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
