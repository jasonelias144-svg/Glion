"""Unit tests for Brick 179 (Suite 196): Cross-World Inter-Organism Apprenticeship & Lineage."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_intergenerational_lineage import (
    WayfarerIntergenerationalLineageEngine,
    export_report_dict,
)


class TestV680WayfarerIntergenerationalLineage(unittest.TestCase):
    def test_signed_lineage_transfer_and_zero_forgetting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerIntergenerationalLineageEngine(db_path=Path(tmp) / "lin.sqlite3")
            try:
                rep = eng.run_intergenerational_lineage_suite()
            finally:
                eng.close()

        self.assertTrue(rep.poisoned_lineage_rejected)
        self.assertTrue(rep.signed_capsule_verified)
        self.assertGreaterEqual(rep.apprenticeship_board_replies, 1)
        self.assertEqual(rep.guided_reef_generation, 2)
        self.assertTrue(rep.guided_reef_replay_verified)
        self.assertTrue(rep.juvenile_cold_reopen_verified)
        self.assertEqual(rep.unmentored_probes_passed, 1)
        self.assertEqual(rep.apprenticed_probes_passed, 4)
        self.assertGreaterEqual(rep.mastery_gain, 0.70)
        self.assertTrue(rep.solo_chno_conserved)
        self.assertTrue(rep.zero_forgetting_verified)
        self.assertEqual(rep.lineage_integrity_l, 1.0)

    def test_ethics_cold_reopen_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerIntergenerationalLineageEngine(db_path=Path(tmp) / "lin_eth.sqlite3")
            try:
                rep = eng.run_intergenerational_lineage_suite()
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
