"""Unit tests for Brick 96: Glion v3.8.0 Acorn-to-Oak Control Plane (/oak, POST /oak/grow) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import AcornToOakGrowthEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV380OakControlPlane(unittest.TestCase):
    def test_v380_oak_endpoints_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            oak_summary=AcornToOakGrowthEngine.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/oak", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["oak"]["layers_grown"], 4)
            self.assertTrue(data["oak"]["simulated_corruption_failover_ok"])

            req = urllib.request.Request(
                f"{url}/oak/grow",
                data=json.dumps({"max_shard_bytes": 72 * 1024}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                grown = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(grown["oak"]["total_nodes_created"], 16)
            self.assertEqual(grown["oak"]["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "oak"]), 0)


if __name__ == "__main__":
    unittest.main()
