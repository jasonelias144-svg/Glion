"""Unit test for Glion v3.4.0 Topology Control Plane (/topology, POST /topology/navigate) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import TopologicalNavigationEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestTopologyControlPlaneV34(unittest.TestCase):
    def test_topology_endpoints_and_cli(self) -> None:
        snap = TopologicalNavigationEngine.run_demo_snapshot()
        srv = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), port=0, topology_summary=snap)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/topology", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["topology"]["topologies_solved"], 3)

            req = urllib.request.Request(
                f"{url}/topology/navigate",
                data=json.dumps({"preset": "filesystem_tree", "enable_glion_controller": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                nav_data = json.loads(resp.read().decode("utf-8"))
            self.assertTrue(nav_data["episode"]["coherence_upright"])
            self.assertEqual(nav_data["episode"]["hazards_triggered"], 0)
        finally:
            srv.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "topology"]), 0)


if __name__ == "__main__":
    unittest.main()
