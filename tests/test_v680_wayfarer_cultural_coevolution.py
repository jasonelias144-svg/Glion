"""Unit tests for Brick 177 (Suite 194): Multi-Organism Cultural Exchange & Co-Evolution."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_cultural_coevolution import (
    WayfarerCulturalCoevolutionEngine,
    export_report_dict,
)


class TestV680WayfarerCulturalCoevolution(unittest.TestCase):
    def test_triangular_exchange_and_coevolution_gain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerCulturalCoevolutionEngine(db_path=Path(tmp) / "coev.sqlite3")
            try:
                rep = eng.run_cultural_coevolution_benchmark()
            finally:
                eng.close()

        self.assertEqual(rep.organisms_active, 3)
        self.assertEqual(rep.triangular_seams_bound, 3)
        self.assertEqual(rep.cross_world_302_visits, 3)
        self.assertEqual(rep.noticeboard_motifs_pinned, 9)
        self.assertGreaterEqual(rep.cross_organism_encounters, 3)
        self.assertTrue(rep.monoculture_attack_blocked)
        self.assertEqual(rep.isolated_mean_repertoire, 1.0)
        self.assertEqual(rep.coevolved_mean_repertoire, 3.0)
        self.assertEqual(rep.hybrids_synthesized_total, 6)
        self.assertGreaterEqual(rep.coevolution_fitness_gain, 0.45)
        self.assertTrue(rep.reef_chno_conserved)
        self.assertEqual(rep.coevolution_integrity_c, 1.0)

    def test_ethics_cold_reopen_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerCulturalCoevolutionEngine(db_path=Path(tmp) / "coev_eth.sqlite3")
            try:
                rep = eng.run_cultural_coevolution_benchmark()
            finally:
                eng.close()

        payload = export_report_dict(rep)
        self.assertEqual(payload["ethics_hazards_vetoed"], 2)
        self.assertEqual(payload["ethics_leaks"], 0)
        self.assertTrue(payload["sqlite_cold_reopen_verified"])
        self.assertTrue(payload["taxonomy_zoom_verified"])
        self.assertEqual(payload["lateral_bridges_wired"], 3)


if __name__ == "__main__":
    unittest.main()
