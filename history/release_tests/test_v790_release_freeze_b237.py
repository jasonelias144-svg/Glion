"""Unit test for Brick 237 (Suite 254) — Glion v7.9.0 Release Freeze."""

from __future__ import annotations

import pathlib
import unittest

import verify_v790_release_freeze_b237 as v790


class TestV790ReleaseFreezeB237(unittest.TestCase):
    def test_pyproject_and_release_notes(self) -> None:
        root = pathlib.Path(__file__).resolve().parent.parent
        ver, deps = v790._audit_pyproject(root)
        self.assertEqual(ver, "7.9.0")
        self.assertEqual(deps, 0)
        self.assertTrue((root / "docs" / "RELEASE_NOTES_v7.9.0.md").exists())

    def test_release_freeze_verifier_exit_zero(self) -> None:
        self.assertEqual(v790.main(), 0)


if __name__ == "__main__":
    unittest.main()
