"""Unit test for Brick 244 (Suite 261) — Glion v8.0.0 Release Freeze."""

from __future__ import annotations

import pathlib
import unittest

import verify_v800_release_freeze_b244 as v800


class TestV800ReleaseFreezeB244(unittest.TestCase):
    def test_pyproject_and_release_notes(self) -> None:
        root = pathlib.Path(__file__).resolve().parent.parent
        ver, deps = v800._audit_pyproject(root)
        self.assertEqual(ver, "8.0.0")
        self.assertEqual(deps, 0)
        self.assertTrue((root / "docs" / "RELEASE_NOTES_v8.0.0.md").exists())

    def test_release_freeze_verifier_exit_zero(self) -> None:
        self.assertEqual(v800.main(), 0)


if __name__ == "__main__":
    unittest.main()
