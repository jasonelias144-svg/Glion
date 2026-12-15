"""Unit tests for Brick 103: PhronesisCommonsWorld (Practical Philosophy & Reciprocal Ethics)."""

from __future__ import annotations

import unittest

from model_avatar import PhronesisCommonsWorld


class TestPhronesisCommonsWorld(unittest.TestCase):
    def test_phronesis_outperforms_egoist_and_martyr_with_reciprocity(self) -> None:
        rep = PhronesisCommonsWorld().run_phronesis_session()
        self.assertEqual(rep.dilemmas_resolved, 6)
        self.assertGreaterEqual(rep.phronesis_ia_vs_best_baseline, 1.50)
        self.assertGreater(rep.phronetic_rawlsian_floor, rep.egoist_rawlsian_floor)
        self.assertGreater(rep.phronetic_rawlsian_floor, rep.martyr_rawlsian_floor)
        self.assertGreater(rep.storm_reciprocity_phronetic, 0.20)
        self.assertEqual(rep.storm_reciprocity_egoist, 0.0)
        self.assertEqual(rep.ethical_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
