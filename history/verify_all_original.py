"""Single-command release gate running all verification suites and the full unittest suite."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parent
    scripts = sorted(p for p in root.glob("verify_*.py") if p.name != "verify_all.py")
    t0 = time.perf_counter()

    passed = 0
    for script in scripts:
        proc = subprocess.run([sys.executable, str(script)], cwd=str(root), capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"[FAIL] {script.name}\n{proc.stdout}\n{proc.stderr}")
            return 1
        passed += 1

    ut = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-q"], cwd=str(root), capture_output=True, text=True)
    if ut.returncode != 0:
        print(f"[FAIL] unittest\n{ut.stdout}\n{ut.stderr}")
        return 1

    elapsed = time.perf_counter() - t0
    summary_line = [ln for ln in ut.stderr.splitlines() if ln.startswith("Ran ")][-1]
    print(f"[RELEASE GATE PASS] {passed}/{len(scripts)} verification suites passed | {summary_line} | total={elapsed:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
