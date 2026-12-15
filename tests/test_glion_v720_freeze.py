"""Unit tests for Brick 192 (Suite 209): Glion v7.2.0 Unified Base-Networks & MycoNet Freeze."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.glion_base_network_suite_engine import GlionBaseNetworkSuiteEngine


class TestGlionV720Freeze(unittest.TestCase):
    def test_v720_unified_snapshot_control_plane_and_cli(self) -> None:
        snap = GlionBaseNetworkSuiteEngine.run_demo_snapshot()
        self.assertEqual(snap["version"], "7.2.0")
        self.assertEqual(snap["v710_base_network_integrity"], 1.0)
        self.assertEqual(snap["v720_myconet_integrity"], 1.0)
        self.assertEqual(snap["v720_unified_base_network_integrity"], 1.0)
        self.assertTrue(snap["myconet_trimodal_consensus"])
        self.assertEqual(snap["v720_total_ethics_hazards_vetoed"], 14)
        self.assertEqual(snap["v720_total_ethics_leaks"], 0)

        server = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), port=0, base_networks_summary=snap)
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/base-networks", timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
            self.assertEqual(data["base_networks"]["version"], "7.2.0")
            self.assertEqual(data["base_networks"]["v720_myconet_integrity"], 1.0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "base-networks"]), 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "myconet"]), 0)


if __name__ == "__main__":
    unittest.main()
