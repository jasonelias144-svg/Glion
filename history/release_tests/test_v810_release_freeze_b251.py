"""Unit test for Brick 251 (Suite 268) — Glion v8.1.0 Release Freeze."""

from __future__ import annotations

import pathlib
import unittest

import verify_v810_release_freeze_b251 as v810


class TestV810ReleaseFreezeB251(unittest.TestCase):
    def test_pyproject_and_release_notes(self) -> None:
        root = pathlib.Path(__file__).resolve().parent.parent
        ver, deps, has_pkg = v810._audit_pyproject(root)
        self.assertEqual(ver, "8.1.0")
        self.assertEqual(deps, 0)
        self.assertTrue(has_pkg)
        self.assertTrue((root / "docs" / "RELEASE_NOTES_v8.1.0.md").exists())

    def test_release_freeze_verifier_exit_zero(self) -> None:
        self.assertEqual(v810.main(), 0)


if __name__ == "__main__":
    unittest.main()
