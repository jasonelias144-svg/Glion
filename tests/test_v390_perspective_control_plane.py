"""Unit tests for Brick 98: Glion v3.9.0 Spiral Perspective Control Plane (/perspective, POST /perspective/interpret) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import SpiralPerspectiveEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV390PerspectiveControlPlane(unittest.TestCase):
    def test_v390_perspective_endpoints_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            perspective_summary=SpiralPerspectiveEngine.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/perspective", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["perspective"]["pass3_mean_f1"], 1.0)

            req1 = urllib.request.Request(
                f"{url}/perspective/interpret",
                data=json.dumps({"artifact_id": "obs_04_monolith_hum", "placed_pieces_count": 3}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req1, timeout=5) as resp:
                r1 = json.loads(resp.read().decode("utf-8"))

            req2 = urllib.request.Request(
                f"{url}/perspective/interpret",
                data=json.dumps({"artifact_id": "obs_04_monolith_hum", "placed_pieces_count": 16}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req2, timeout=5) as resp:
                r2 = json.loads(resp.read().decode("utf-8"))

            self.assertEqual(r1["raw_sha256"], r2["raw_sha256"])
            self.assertGreater(r2["revision"]["fidelity_f1"], r1["revision"]["fidelity_f1"])
            self.assertEqual(r2["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "perspective"]), 0)


if __name__ == "__main__":
    unittest.main()
