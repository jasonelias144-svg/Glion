"""Unit tests for Brick 173 (Suite 190): Adversarial Partition & Byzantine Seam-Recovery."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_byzantine_mesh_recovery import (
    WayfarerByzantineMeshRecoveryEngine,
    export_report_dict,
)


class TestV670WayfarerByzantineMeshRecovery(unittest.TestCase):
    def test_five_byzantine_faults_and_partition_heal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerByzantineMeshRecoveryEngine(db_path=Path(tmp) / "byz.sqlite3")
            try:
                rep = eng.run_byzantine_recovery_benchmark()
            finally:
                eng.close()

        self.assertEqual(rep.byzantine_faults_survived, 5)
        self.assertTrue(rep.tampered_envelope_rejected_422)
        self.assertTrue(rep.rogue_hijack_rejected)
        self.assertTrue(rep.hard_partition_detected)
        self.assertEqual(rep.partition_failover_hops, 2)
        self.assertTrue(rep.partition_failover_reached_reed)
        self.assertTrue(rep.stale_rev1_replay_rejected)
        self.assertTrue(rep.partition_healed_rev3_bound)
        self.assertEqual(rep.healed_primary_hops, 3)
        self.assertTrue(rep.healed_primary_reached_reed)
        self.assertEqual(rep.byzantine_recovery_b, 1.0)

    def test_ethics_cold_reopen_and_export_dict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerByzantineMeshRecoveryEngine(db_path=Path(tmp) / "byz_eth.sqlite3")
            try:
                rep = eng.run_byzantine_recovery_benchmark()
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
