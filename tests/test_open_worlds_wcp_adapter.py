"""Unit tests for Brick 156 — Open-Worlds WCP/0.4 World Interface & Multiverse Adapter."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.open_worlds_wcp_adapter import (
    OpenWorldsWcpAdapterEngine,
    run_wcp_conformance,
)


class TestOpenWorldsWcpAdapter(unittest.TestCase):
    def test_wcp_conformance_and_four_world_passport_journey(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_unit_b156_") as tmpdir:
            eng = OpenWorldsWcpAdapterEngine(db_path=Path(tmpdir) / "wcp.sqlite3")
            try:
                rep = eng.run_wcp_multiverse_suite()
            finally:
                eng.close()

            self.assertEqual(rep.protocol_version, "WCP/0.4")
            self.assertEqual(rep.worlds_wrapped, 4)
            self.assertEqual(rep.worlds_wcp_conformant, 4)
            self.assertEqual(rep.passport_stamps_collected, 12)
            self.assertTrue(rep.passport_offline_verified)
            self.assertEqual(rep.security_attacks_blocked, 20)
            self.assertTrue(rep.unconditional_exit_verified)
            self.assertGreaterEqual(rep.wcp_integrity_i, 0.99)

    def test_persistence_ethics_and_individual_world_conformance(self) -> None:
        snap = OpenWorldsWcpAdapterEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["lateral_bridges_wired"], 3)
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)

        with tempfile.TemporaryDirectory(prefix="glion_unit_b156_w_") as tmpdir:
            eng = OpenWorldsWcpAdapterEngine(db_path=Path(tmpdir) / "wcp2.sqlite3")
            try:
                for world in eng.build_glion_wcp_worlds():
                    res = run_wcp_conformance(world)
                    self.assertTrue(res["passed"], f"{world.entity_id}: {res['failures']}")
            finally:
                eng.close()


if __name__ == "__main__":
    unittest.main()
