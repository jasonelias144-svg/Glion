"""Unit tests for Brick 181 (Suite 198): Full-Stack Live Wayfarer Multiverse Civilization Epoch."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_civilization_epoch import (
    WayfarerCivilizationEpochEngine,
    export_report_dict,
)


class TestV700WayfarerCivilizationEpoch(unittest.TestCase):
    def test_full_stack_epoch_compound_shock_and_lineage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerCivilizationEpochEngine(db_path=Path(tmp) / "civ.sqlite3")
            try:
                rep = eng.run_civilization_epoch()
            finally:
                eng.close()

        self.assertEqual(rep.live_surfaces_concurrent, 7)
        self.assertEqual(rep.treaty_cosignatures_verified, 4)
        self.assertTrue(rep.tamper_attack_422_blocked)
        self.assertTrue(rep.hard_partition_healthz_503)
        self.assertEqual(rep.partition_failover_hops, 2)
        self.assertTrue(rep.partition_healed_rev3_3h)
        self.assertTrue(rep.healthz_recovered_200)
        self.assertTrue(rep.online_snapshot_sha256_verified)
        self.assertEqual(rep.juvenile_g1_probes_passed, 4)
        self.assertTrue(rep.juvenile_zero_forgetting)
        self.assertEqual(rep.civilization_epoch_integrity_e, 1.0)

    def test_ethics_cold_reopen_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerCivilizationEpochEngine(db_path=Path(tmp) / "civ_eth.sqlite3")
            try:
                rep = eng.run_civilization_epoch()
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
