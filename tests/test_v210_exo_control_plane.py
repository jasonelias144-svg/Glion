"""Unit tests for v2.1.0 Exo-Intelligence Control Plane payload."""

from __future__ import annotations

import unittest

from model_avatar import ExoIntelligenceGovernor


class TestV210ExoControlPlane(unittest.TestCase):
    def test_exo_snapshot_dominates_static(self) -> None:
        snap = ExoIntelligenceGovernor.run_demo_snapshot()
        self.assertTrue(snap["dominates_all_static"])
        self.assertEqual(snap["total_tasks"], 6)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
