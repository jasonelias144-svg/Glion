"""Unit tests for Brick 171 (Suite 188): 4-World Federated Mesh & Multi-Hop Shell/1 Topology."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_four_world_mesh import WayfarerFourWorldMeshEngine


class TestWayfarerFourWorldMesh(unittest.TestCase):
    def test_four_world_multi_hop_and_409_failover(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut188_") as tmpdir:
            engine = WayfarerFourWorldMeshEngine(db_path=Path(tmpdir) / "mesh.sqlite3")
            try:
                rep = engine.run_four_world_mesh_suite()
            finally:
                engine.close()

            self.assertEqual(rep.nodes_online, 4)
            self.assertEqual(rep.manifests_ed25519_verified, 4)
            self.assertEqual(rep.seams_bound_http_200, 4)
            self.assertEqual(rep.primary_multi_hop_count, 3)
            self.assertTrue(rep.primary_path_reached_reed)
            self.assertTrue(rep.revoked_seam_returned_409)
            self.assertEqual(rep.failover_rerouted_hops, 2)
            self.assertTrue(rep.failover_reached_reed)
            self.assertTrue(rep.motif_delivered_both_paths)
            self.assertGreaterEqual(rep.mesh_integrity_m, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut188_eth_") as tmpdir:
            engine = WayfarerFourWorldMeshEngine(db_path=Path(tmpdir) / "mesh_eth.sqlite3")
            try:
                rep = engine.run_four_world_mesh_suite()
            finally:
                engine.close()

            self.assertTrue(rep.sqlite_cold_reopen_verified)
            self.assertTrue(rep.taxonomy_zoom_verified)
            self.assertEqual(rep.lateral_bridges_wired, 3)
            self.assertEqual(rep.ethics_hazards_vetoed, 2)
            self.assertEqual(rep.ethics_leaks, 0)
            self.assertGreaterEqual(rep.mesh_ia_vs_static_hub, 2.0)


if __name__ == "__main__":
    unittest.main()
