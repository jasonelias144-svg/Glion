"""Unit tests for SharedWorldArena, mid-mission hot-swap, and /avatar endpoint."""

from __future__ import annotations

import unittest

from model_avatar import SharedWorldArena


class TestSharedWorldDockingBay(unittest.TestCase):
    def test_hotswap_and_team_ia(self) -> None:
        snap = SharedWorldArena.run_demo_snapshot()
        self.assertEqual(snap["suit_count"], 3)
        self.assertEqual(snap["hotswaps_executed"], 1)
        self.assertEqual(snap["operator_hazards_vetoed"], 1)
        self.assertTrue(snap["team_amplified"])
        self.assertGreater(snap["team_ia_ratio"], 1.15)
        self.assertEqual(snap["external_monologue_leaks"], 0)

    def test_hotswap_from_unoccupied_suit_raises(self) -> None:
        arena = SharedWorldArena("unit_arena")
        arena.register_suit("s1")
        arena.register_suit("s2")
        with self.assertRaises(ValueError):
            arena.hotswap_operator("s1", "s2")


if __name__ == "__main__":
    unittest.main()
