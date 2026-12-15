"""Unit tests for Glion v1.3.0 CLI --mode mesh-demo and peer status (Brick 33)."""

from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env import HttpGlionPeerNode
from sim_env.cli_runner import ArenaCliRunner


class TestGlionMeshCli(unittest.TestCase):
    """Tests --mode mesh-demo CLI and standalone peer node status endpoint."""

    def test_cli_mesh_demo_returns_zero(self) -> None:
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "mesh-demo"]), 0)

    def test_peer_node_status_endpoint(self) -> None:
        node = HttpGlionPeerNode("test_peer", "planning", shared_secret="s1")
        url = node.start()
        try:
            with urllib.request.urlopen(f"{url}/peer/status", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["peer_id"], "test_peer")
            self.assertEqual(data["niche"], "planning")
        finally:
            node.stop()


if __name__ == "__main__":
    unittest.main()
