"""Unit tests for NeurogenicWorldRunner (Brick 26)."""

from __future__ import annotations

import unittest

from sim_env import NeurogenicWorldRunner


class TestNeurogenicWorldRunner(unittest.TestCase):
    """Tests live HTTP open-ended climbing with metabolic discipline and failure-driven neurogenesis."""

    def test_recruits_only_on_ceiling_failure_and_grows_g_index(self) -> None:
        report = NeurogenicWorldRunner(failure_threshold=2, seed=99).run_live_http_climb(target_levels=10)
        self.assertEqual(report.levels_solved, 10)
        self.assertEqual(report.final_level_queued, 11)
        self.assertEqual([e.trigger_level for e in report.escalations], [4, 8])
        self.assertEqual([e.graduated_specialist for e in report.escalations], ["mid_http", "frontier_http"])
        self.assertGreater(report.final_g_index, report.initial_g_index)
        self.assertGreaterEqual(report.http_calls_total, 14)


if __name__ == "__main__":
    unittest.main()
