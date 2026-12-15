"""Unit test for Brick 333 (Suite 350 / Glion v9.3.0 Release Freeze)."""

from __future__ import annotations

import unittest

import verify_v930_release_freeze_b333 as freeze_mod


class TestV930ReleaseFreezeB333(unittest.TestCase):
    def test_v930_release_freeze_verifier_passes_all_gates(self) -> None:
        rc = freeze_mod.main()
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
