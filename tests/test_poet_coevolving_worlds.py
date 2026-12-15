"""Unit tests for Brick 154: PoetCoevolvingWorldsEngine (Suite 171)."""
from __future__ import annotations

import unittest

from sim_env.poet_coevolving_worlds import PoetCoevolvingWorldsEngine


class TestPoetCoevolvingWorlds(unittest.TestCase):
    def test_minimal_criterion_and_stepping_stone_advantage(self) -> None:
        snap = PoetCoevolvingWorldsEngine.run_demo_snapshot()
        self.assertTrue(snap["trivial_world_rejected_mc"])
        self.assertTrue(snap["impossible_world_rejected_mc"])
        self.assertGreaterEqual(snap["environments_admitted_mc"], 2)
        self.assertGreaterEqual(snap["stepping_stone_advantage"], 0.08)
        self.assertTrue(snap["all_pair_organisms_diploid"])
        self.assertTrue(snap["all_pair_organisms_constitutional"])

    def test_persistence_and_containment(self) -> None:
        snap = PoetCoevolvingWorldsEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)
        self.assertGreaterEqual(snap["poet_integrity_p"], 0.99)


if __name__ == "__main__":
    unittest.main()
