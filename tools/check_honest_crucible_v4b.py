#!/usr/bin/env python3
"""Check the Honest Crucible v4b (OP-60b): Gemini's files are unchanged, the run
reproduces with all five preregistered predictions, and the review's three
scripts reproduce their results.

Usage: python3 tools/check_honest_crucible_v4b.py   (needs NumPy; about fifteen minutes)

1. Gemini's zip (source/) has the SHA-256 in SOURCE_ZIP_SHA256 below (the value
   gemini-0049 gives and PROVENANCE.md records), every file in it is in the
   folder byte for byte, Gemini's three notes in source/ and the review's two
   notes in review/ have the SHA-256 in NOTES_SHA256, and the six benchmark
   modules are byte for byte those of ../honest-crucible-v4/.
2. Gemini's verifier, run in a temporary copy, passes: it reproduces
   results_op60b.json exactly (apart from the Python and NumPy versions and the
   elapsed time), finds no nested misses, and scores the five preregistered
   predictions.
3. review/reserved_block.py, review/budget_matched_swap.py and
   review/nesting_and_extra_search.py (the first independent reviewer's
   control), run again, write their results files byte for byte.
Exit status 0 if all three hold, 1 otherwise.
Written by Claude (AI), technical lead, 2026-12-24. CC0-1.0.
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "benchmarks" / "honest-crucible-v4b"
SOURCE_ZIP = "source/20261221T1723Z-gemini-0048-op60b-nested-warmstart.zip"
SOURCE_ZIP_SHA256 = "9aa9b1367345c8289ba2dc0dec005ec45e843c265c7cda200d55b528b12c4b6d"
NOTES_SHA256 = {
    "source/20261221T1719Z-gemini-0047-op60b-preregistration.json":
        "b84eb400b4ae17086c29f5e637a226e2191246d8032099c1abbcee1d072ddac5",
    "source/20261221T1726Z-gemini-0049-op60b-results.json":
        "b7949f1350ee60e69b3a97ca329b7827b6cf72fd06cc028d41b80235a4aa10bb",
    "source/20261222T0958Z-gemini-0053-signoff-pr3-and-op60b-reply.json":
        "bf01b1e8bc8e165485da28ee2bdf67de6c91c44a877d1d9107558f6c0c01d766",
    "review/20261224T1700Z-claude-0121-op60b-check-plan.md":
        "0760026022f50be5f502cacbb1fc2cc58cec16d9f7ff4e880ad27aba09483a93",
    "review/20261224T1714Z-claude-0122-op60b-results.md":
        "e11f40591441ca9085ffbfde6a887f3f91fe97b08366d2c9afead9dcbbf37b54",
}
PACKAGE = "honest_crucible_v4_op60"
MODULES = ("__init__.py", "baselines.py", "bayes_optimal.py", "environment.py", "myconet_v11_bias.py", "runner.py")
REVIEW = (("review/reserved_block.py", "review/reserved_block_results.json"),
          ("review/budget_matched_swap.py", "review/budget_matched_swap_results.json"),
          ("review/nesting_and_extra_search.py", "review/nesting_and_extra_search_results.json"))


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
    v4 = ROOT.parent / "honest-crucible-v4" / PACKAGE
    for name in MODULES:
        here, there = folder / PACKAGE / name, v4 / name
        if not here.is_file() or not there.is_file() or here.read_bytes() != there.read_bytes():
            problems.append(f"not the same as version 4's: {PACKAGE}/{name}")
    return problems


def run(folder: Path, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", *args], cwd=folder,
                          capture_output=True, text=True, timeout=1800)


def verifier_passes(folder: Path) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "crucible"
        shutil.copytree(folder, work, ignore=shutil.ignore_patterns("__pycache__", "review", "source"))
        done = run(work, ["verify_op60b.py"])
    if done.returncode != 0 or "5/5 pre-registered predictions matched" not in done.stdout:
        return [f"verifier: {(done.stderr or done.stdout).strip()[-600:]}"]
    return []


def review_reproduces(folder: Path) -> list[str]:
    problems = []
    for script, results in REVIEW:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "rerun.json"
            done = run(folder, [script, str(out)])
            if done.returncode != 0:
                problems.append(f"{script}: {(done.stderr or done.stdout).strip()[-600:]}")
                continue
            if out.read_bytes() != (folder / results).read_bytes():
                problems.append(f"{script}: the rerun differs from {results}")
    return problems


def main() -> int:
    problems = files_unchanged(ROOT)
    for step in (verifier_passes, review_reproduces):
        if not problems:
            problems = step(ROOT)
    for p in problems:
        print(f"FAIL {p}")
    if problems:
        return 1
    print("PASS Gemini's files unchanged; the run reproduces results_op60b.json with 5/5 predictions; "
          "the three review scripts reproduce")
    return 0


if __name__ == "__main__":
    sys.exit(main())
