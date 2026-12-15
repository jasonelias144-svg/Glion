"""Unit tests for Brick 159 — Catalytic Mass-Conservation Ecology WCP/0.4 World."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.catalytic_conservation_ecology import (
    CatalyticConservationEcologyEngine,
)


class TestCatalyticConservationEcology(unittest.TestCase):
    def test_conservation_replay_and_catalytic_yield(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_unit_b159_") as tmpdir:
            eng = CatalyticConservationEcologyEngine(db_path=Path(tmpdir) / "cat.sqlite3", seed=159)
            try:
                rep = eng.run_catalytic_ecology_suite()
            finally:
                eng.close()

            self.assertTrue(rep.all_rules_stoichiometrically_balanced)
            self.assertTrue(rep.mass_conserved_exact)
            self.assertEqual(rep.initial_atoms_chno, rep.final_atoms_chno)
            self.assertEqual(rep.catalytic_acts_accepted, 12)
            self.assertTrue(rep.matter_injection_cheat_refused)
            self.assertTrue(rep.depleted_reactant_refused)
            self.assertTrue(rep.deterministic_replay_exact)
            self.assertGreater(rep.catalyzed_complex_yield, rep.uncatalyzed_control_yield)
            self.assertTrue(rep.ed25519_passport_verified)
            self.assertGreaterEqual(rep.catalytic_integrity_c, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        snap = CatalyticConservationEcologyEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["lateral_bridges_wired"], 3)
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
