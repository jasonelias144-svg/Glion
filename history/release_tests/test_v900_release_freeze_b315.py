"""Unit test for Brick 315 (Suite 332 / Glion v9.0.0 Release Freeze)."""

from __future__ import annotations

import unittest

from verify_v900_release_freeze_b315 import main as verify_v900_release_freeze


class TestV900ReleaseFreezeB315(unittest.TestCase):
    def test_release_freeze_all_gates_pass(self) -> None:
        self.assertEqual(verify_v900_release_freeze(), 0)


if __name__ == "__main__":
    unittest.main()
