"""Unit tests for Brick 187: Glion v7.1.0 Base-Networks Suite Engine & Control Plane."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.glion_base_network_suite_engine import GlionBaseNetworkSuiteEngine


class TestGlionV710BaseNetworks(unittest.TestCase):
    def test_base_network_suite_and_control_plane(self) -> None:
        snap = GlionBaseNetworkSuiteEngine.run_demo_snapshot()
        self.assertIn(snap["version"], ("7.1.0", "7.2.0"))
        self.assertEqual(snap["v710_base_network_integrity"], 1.0)
        self.assertGreaterEqual(snap["v710_base_network_mean_ia"], 1.6)
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 6)
        self.assertEqual(snap["total_ethics_leaks"], 0)

        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            base_networks_summary=snap,
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/base-networks", timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
            self.assertIn(data["base_networks"]["version"], ("7.1.0", "7.2.0"))
            self.assertEqual(data["base_networks"]["v710_base_network_integrity"], 1.0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "base-networks"]), 0)


if __name__ == "__main__":
    unittest.main()
