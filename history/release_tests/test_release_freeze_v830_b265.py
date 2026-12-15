"""Unit tests for Brick 265 (Suite 282 / Glion v8.3.0 Release Freeze)."""

from __future__ import annotations

import pathlib
import subprocess
import sys
import unittest


class TestReleaseFreezeV830B265(unittest.TestCase):
    def test_clean_room_freeze_verifier_passes(self) -> None:
        root = pathlib.Path(__file__).resolve().parents[1]
        proc = subprocess.run(
            [sys.executable, "-I", str(root / "verify_v830_release_freeze_b265.py")],
            cwd=str(root),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + "\n" + proc.stderr)
        self.assertIn("B_v830=1.0000 (8/8 gates)", proc.stdout)

    def test_freeze_sha_deterministic(self) -> None:
        root = pathlib.Path(__file__).resolve().parents[1]
        out1 = subprocess.check_output(
            [sys.executable, "-I", str(root / "verify_v830_release_freeze_b265.py")],
            cwd=str(root),
            text=True,
        )
        out2 = subprocess.check_output(
            [sys.executable, "-I", str(root / "verify_v830_release_freeze_b265.py")],
            cwd=str(root),
            text=True,
        )
        line1 = [ln for ln in out1.splitlines() if ln.startswith("RESULT:")][-1]
        line2 = [ln for ln in out2.splitlines() if ln.startswith("RESULT:")][-1]
        self.assertEqual(line1, line2)


if __name__ == "__main__":
    unittest.main()
