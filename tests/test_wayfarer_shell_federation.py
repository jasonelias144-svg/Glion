"""Unit tests for Brick 162 — Open-Worlds Shell/1 Dodecahedral Federation."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_shell_federation import WayfarerShellFederationEngine


class TestWayfarerShellFederation(unittest.TestCase):
    def test_official_vectors_seam_handshake_and_http_binding(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_unit_b162_") as tmpdir:
            eng = WayfarerShellFederationEngine(db_path=Path(tmpdir) / "sh.sqlite3")
            try:
                rep = eng.run_shell_federation_suite()
            finally:
                eng.close()

            self.assertEqual(rep.shell_protocol_version, "open-worlds.shell/1")
            self.assertEqual(rep.official_vectors_verified, 5)
            self.assertEqual(rep.dodecahedron_faces_count, 12)
            self.assertTrue(rep.twist_involution_verified)
            self.assertTrue(rep.glion_wayfarer_seam_bound)
            self.assertTrue(rep.http_visit_redirect_302_verified)
            self.assertTrue(rep.http_invalid_422_and_conflict_409_verified)
            self.assertTrue(rep.release_closed_route_409_verified)
            self.assertTrue(rep.face_reuse_with_new_neighbor_verified)
            self.assertGreaterEqual(rep.shell_integrity_f, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        snap = WayfarerShellFederationEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["lateral_bridges_wired"], 3)
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
