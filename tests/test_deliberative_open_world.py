"""Unit tests for Brick 39: DeliberativeOpenWorldRunner."""

from __future__ import annotations

import unittest

from sim_env.deliberative_open_world_runner import DeliberativeOpenWorldRunner


class TestDeliberativeOpenWorld(unittest.TestCase):
    def test_inner_theater_drives_open_world_and_compounding_intuition(self) -> None:
        runner = DeliberativeOpenWorldRunner(seed=7)
        rep = runner.run_deliberative_climb(levels=8)
        self.assertEqual(rep.levels_solved, 8)
        self.assertEqual(rep.total_impulses_vetoed, 8)
        self.assertEqual(rep.engrams_consolidated, 8)
        self.assertGreaterEqual(rep.intuition_guided_levels, 4)
        self.assertLess(rep.late_mean_cost_ratio, rep.early_mean_cost_ratio)
        self.assertEqual(rep.external_monologue_leaks, 0)
        self.assertEqual(rep.conscious_queries_issued, 0)


if __name__ == "__main__":
    unittest.main()
