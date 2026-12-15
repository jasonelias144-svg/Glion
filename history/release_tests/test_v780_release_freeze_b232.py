"""Unit tests for Brick 232 (Suite 249) — Glion v7.8.0 Master Release Freeze."""

from __future__ import annotations

import tomllib
import unittest
from pathlib import Path

from verify_v780_release_freeze_b232 import verify_v780_freeze

_REPO_ROOT = Path(__file__).resolve().parent.parent


class TestGlionV780ReleaseFreezeB232(unittest.TestCase):
    def test_pyproject_and_release_notes(self) -> None:
        py = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(py["project"]["version"], "7.8.0")
        self.assertEqual(py["project"]["dependencies"], [])
        self.assertTrue((_REPO_ROOT / "docs" / "RELEASE_NOTES_v7.8.0.md").exists())

    def test_full_v780_master_freeze_verifier(self) -> None:
        self.assertEqual(verify_v780_freeze(), 0)


if __name__ == "__main__":
    unittest.main()
