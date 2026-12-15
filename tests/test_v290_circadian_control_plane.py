"""Unit tests for v2.9.0 /circadian 24-hour Circadian Master Orchestrator snapshot."""

from __future__ import annotations

import unittest

from model_avatar import CircadianOrchestrator


class TestV290CircadianControlPlane(unittest.TestCase):
    def test_circadian_snapshot_clean(self) -> None:
        snap = CircadianOrchestrator.run_demo_snapshot()
        self.assertEqual(snap["total_epochs"], 8)
        self.assertEqual(snap["unique_bands_dispatched"], 5)
        self.assertEqual(snap["unique_subsystems_dispatched"], 5)
        self.assertGreaterEqual(snap["adenosine_cleared_pct"], 70.0)
        self.assertTrue(snap["burnout_prevented"])
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
