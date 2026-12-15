"""Unit tests for Brick 83 PlanarRobotPhysicsSim (2D rigid-body physics & sim-to-real locomotion)."""

from __future__ import annotations

import unittest

from model_avatar import PlanarRobotPhysicsSim


class TestPlanarRobotPhysicsSim(unittest.TestCase):
    def test_four_regime_sim_to_real_locomotion(self) -> None:
        rep = PlanarRobotPhysicsSim().run_sim_to_real_benchmark()
        self.assertEqual(rep.regimes_tested, 4)
        self.assertEqual(rep.regimes_survived, 4)
        self.assertGreater(rep.nominal_distance_m, 1.5)
        self.assertFalse(rep.passive_baseline_survived)
        self.assertGreaterEqual(rep.actuator_overdrive_vetoed, 1)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
