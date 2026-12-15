"""Unit tests for Brick 172 (Suite 189): Glion v6.6.0 Multiverse Mesh Control Plane."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.multiverse_mesh_suite_engine import MultiverseMeshSuiteEngine


class TestV660MultiverseMeshControlPlane(unittest.TestCase):
    def test_unified_multiverse_mesh_snapshot(self) -> None:
        snap = MultiverseMeshSuiteEngine.run_demo_snapshot(force_refresh=True)
        self.assertEqual(snap["version"], "6.6.0")
        self.assertTrue(snap["rehearsal_verify_py_passed"])
        self.assertEqual(snap["longitudinal_editions_completed"], 3)
        self.assertGreaterEqual(snap["longitudinal_generation_gain"], 3)
        self.assertTrue(snap["longitudinal_zero_forgetting"])
        self.assertEqual(snap["mesh_nodes_online"], 4)
        self.assertEqual(snap["mesh_primary_hops"], 3)
        self.assertEqual(snap["mesh_revoked_409_failover_hops"], 2)
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 6)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertGreaterEqual(snap["multiverse_mesh_integrity_u"], 0.99)
        self.assertGreaterEqual(snap["multiverse_mesh_mean_ia"], 3.0)

    def test_http_routes_and_cli_mode(self) -> None:
        snap = MultiverseMeshSuiteEngine.run_demo_snapshot()
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            multiverse_mesh_summary=snap,
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/multiverse-mesh", timeout=15) as r:
                self.assertEqual(r.status, 200)
                data = json.loads(r.read().decode("utf-8"))["multiverse_mesh"]
                self.assertEqual(data["mesh_nodes_online"], 4)
            req = urllib.request.Request(
                f"{url}/multiverse-mesh/run",
                data=b"{}",
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as r2:
                self.assertEqual(r2.status, 200)
                data2 = json.loads(r2.read().decode("utf-8"))["multiverse_mesh"]
                self.assertTrue(data2["rehearsal_verify_py_passed"])
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "multiverse-mesh"]), 0)


if __name__ == "__main__":
    unittest.main()
