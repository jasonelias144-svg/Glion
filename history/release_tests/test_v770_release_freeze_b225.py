"""Unit tests for Brick 225 (Suite 242): Glion v7.7.0 Release Freeze."""
from __future__ import annotations

import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent


class TestGlionV770ReleaseFreezeB225(unittest.TestCase):
    def test_pyproject_and_release_notes(self) -> None:
        pyproj = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(pyproj["project"]["version"], "7.7.0")
        self.assertEqual(pyproj["project"]["dependencies"], [])
        self.assertTrue((_REPO_ROOT / "docs" / "RELEASE_NOTES_v7.7.0.md").exists())

    def test_freeze_verifier_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(_REPO_ROOT / "verify_v770_release_freeze_b225.py")],
            cwd=str(_REPO_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
        self.assertIn("PASS [Brick 225 / Suite 242 — Glion v7.7.0 Release Freeze]", proc.stdout)
        self.assertIn("B_v770=1.0000 (7/7 gates)", proc.stdout)


if __name__ == "__main__":
    unittest.main()
