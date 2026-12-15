"""Unit tests for Brick 175 (Suite 192): Live Disaster Recovery & Key-Rotation Drill."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_disaster_recovery_drill import (
    WayfarerDisasterRecoveryDrillEngine,
    export_report_dict,
)


class TestV670WayfarerDisasterRecoveryDrill(unittest.TestCase):
    def test_corruption_restore_and_key_rotation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerDisasterRecoveryDrillEngine(db_path=Path(tmp) / "dr.sqlite3")
            try:
                rep = eng.run_disaster_recovery_drill()
            finally:
                eng.close()

        self.assertEqual(rep.pre_disaster_revision, 5)
        self.assertEqual(rep.pre_disaster_generation, 2)
        self.assertTrue(rep.live_db_corruption_detected)
        self.assertTrue(rep.tampered_snapshot_rejected)
        self.assertTrue(rep.zero_loss_restore_verified)
        self.assertTrue(rep.replay_sha256_bit_identical)
        self.assertTrue(rep.chno_conserved_after_restore)
        self.assertTrue(rep.gen1_retired_returned_409)
        self.assertTrue(rep.gen2_key_distinct_verified)
        self.assertTrue(rep.gen2_seam_rebound_302)
        self.assertEqual(rep.dr_integrity_d, 1.0)

    def test_ethics_cold_reopen_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerDisasterRecoveryDrillEngine(db_path=Path(tmp) / "dr_eth.sqlite3")
            try:
                rep = eng.run_disaster_recovery_drill()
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
