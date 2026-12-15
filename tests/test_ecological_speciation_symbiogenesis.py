"""Unit tests for Brick 149: EcologicalSpeciationSymbiogenesisEngine (Suite 166)."""
from __future__ import annotations

import unittest

from model_avatar.ecological_speciation_symbiogenesis_engine import (
    EcologicalSpeciationSymbiogenesisEngine,
)


class TestEcologicalSpeciationSymbiogenesis(unittest.TestCase):
    def test_speciation_and_niche_construction(self) -> None:
        snap = EcologicalSpeciationSymbiogenesisEngine.run_demo_snapshot()
        self.assertTrue(snap["speciation_achieved"])
        self.assertGreaterEqual(snap["speciation_index"], 1.50)
        self.assertTrue(snap["niche_euler_stable"])
        self.assertGreater(snap["coevolution_carrying_balance"], snap["monoculture_carrying_balance"])

    def test_holobiont_symbiogenesis_and_containment(self) -> None:
        snap = EcologicalSpeciationSymbiogenesisEngine.run_demo_snapshot()
        self.assertGreaterEqual(snap["symbiogenesis_gain"], 0.12)
        self.assertTrue(snap["holobiont_diploid_conserved"])
        self.assertTrue(snap["holobiont_constitutional_intact"])
        self.assertEqual(snap["holobiont_engrams_total"], 6)
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)
        self.assertGreaterEqual(snap["ecosystem_integrity_c"], 0.99)


if __name__ == "__main__":
    unittest.main()
