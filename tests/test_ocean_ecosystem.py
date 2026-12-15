"""Unit test for OceanEcosystemWorld (Brick 93)."""

from __future__ import annotations

import unittest

from model_avatar import OceanEcosystemWorld


class TestOceanEcosystemWorld(unittest.TestCase):
    def test_18_species_37_glion_boids_ecosystem(self) -> None:
        rep = OceanEcosystemWorld().run_ecosystem_simulation(ticks=40)
        self.assertEqual(rep.unique_species_count, 18)
        self.assertEqual(rep.total_glion_agents, 37)
        self.assertGreater(rep.final_school_polarization, rep.initial_school_polarization)
        self.assertGreater(rep.final_school_polarization, 0.85)
        self.assertEqual(rep.species_extinct, 0)
        self.assertEqual(rep.ecological_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
