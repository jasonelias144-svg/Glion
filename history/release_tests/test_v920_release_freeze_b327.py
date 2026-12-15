"""Unit test for Brick 327 (Suite 344 / Glion v9.2.0 Release Freeze)."""

from __future__ import annotations

import unittest

import verify_v920_release_freeze_b327


class TestV920ReleaseFreezeB327(unittest.TestCase):
    def test_release_freeze_verifier_passes(self) -> None:
        self.assertEqual(verify_v920_release_freeze_b327.main(), 0)


if __name__ == "__main__":
    unittest.main()
