"""Unit tests for Brick 217 (Suite 234): Glion v7.6.0 Master Release Freeze."""
from __future__ import annotations

import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent


class TestV760ReleaseFreezeB217(unittest.TestCase):
    def test_pyproject_and_release_notes(self) -> None:
        pyproject = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(pyproject["project"]["version"], "7.6.0")
        self.assertEqual(pyproject["project"]["dependencies"], [])
        self.assertTrue((_REPO_ROOT / "docs" / "RELEASE_NOTES_v7.6.0.md").exists())

    def test_master_freeze_verifier(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(_REPO_ROOT / "verify_v760_release_freeze_b217.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("PASS [Brick 217 / Suite 234 — Glion v7.6.0 Release Freeze]", proc.stdout)
        self.assertIn("B_v760=1.0000 (8/8 gates)", proc.stdout)


if __name__ == "__main__":
    unittest.main()
