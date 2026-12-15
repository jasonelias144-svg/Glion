"""Unit tests for Brick 157 — Open-Worlds WCP/0.4 Multiverse Registry, Key Succession & HTTP Gateway."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.open_worlds_multiverse_registry import (
    OpenWorldsMultiverseRegistryEngine,
)


class TestOpenWorldsMultiverseRegistry(unittest.TestCase):
    def test_registry_federation_succession_and_http_gateway(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_unit_b157_") as tmpdir:
            eng = OpenWorldsMultiverseRegistryEngine(db_path=Path(tmpdir) / "reg.sqlite3")
            try:
                rep = eng.run_registry_and_gateway_suite()
            finally:
                eng.close()

            self.assertEqual(rep.protocol_version, "WCP/0.4")
            self.assertEqual(rep.worlds_admitted_to_registry, 4)
            self.assertTrue(rep.broken_world_rejected)
            self.assertTrue(rep.self_listing_rejected)
            self.assertTrue(rep.unauthorized_removal_rejected)
            self.assertTrue(rep.nested_multiverse_federated)
            self.assertTrue(rep.succession_lineage_verified)
            self.assertTrue(rep.retired_key_act_refused)
            self.assertTrue(rep.retired_key_leave_honored)
            self.assertTrue(rep.equivocation_fork_rejected)
            self.assertTrue(rep.http_gateway_roundtrip_verified)
            self.assertGreaterEqual(rep.registry_integrity_r, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        snap = OpenWorldsMultiverseRegistryEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["lateral_bridges_wired"], 3)
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
