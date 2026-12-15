"""Unit tests for Brick 161 — Wayfarer Commons Native Room Bridge & Office Replay."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_commons_bridge import WayfarerCommonsBridgeEngine


class TestWayfarerCommonsBridge(unittest.TestCase):
    def test_wayfarer_office_contract_and_cold_replay(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_unit_b161_") as tmpdir:
            eng = WayfarerCommonsBridgeEngine(db_path=Path(tmpdir) / "wf.sqlite3")
            try:
                rep = eng.run_wayfarer_integration_suite()
            finally:
                eng.close()

            self.assertEqual(rep.template_id, "glion-biome-reef@1")
            self.assertEqual(rep.room_steps_completed, 5)
            self.assertEqual(rep.meiotic_generation_reached, 2)
            self.assertTrue(rep.invalid_choice_rejected)
            self.assertTrue(rep.stale_revision_rejected)
            self.assertTrue(rep.duplicate_request_idempotent)
            self.assertTrue(rep.relay_solo_turn_rejected)
            self.assertTrue(rep.observe_non_mutating)
            self.assertTrue(rep.elemental_conservation_exact)
            self.assertTrue(rep.office_ledger_cold_replay_exact)
            self.assertGreaterEqual(rep.wayfarer_integrity_w, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        snap = WayfarerCommonsBridgeEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["lateral_bridges_wired"], 3)
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
