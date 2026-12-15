"""Unit tests for v2.2.0 Continuous Evolution Control Plane snapshot."""

from __future__ import annotations

import unittest

from model_avatar import ContinuousEvolutionEngine


class TestV220EvolutionControlPlane(unittest.TestCase):
    def test_evolve_demo_snapshot(self) -> None:
        snap = ContinuousEvolutionEngine.run_demo_snapshot()
        self.assertEqual(snap["verified_creations"], 6)
        self.assertTrue(snap["sustained_non_zero_hunger"])
        self.assertEqual(snap["noise_traps_rejected"], 2)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
