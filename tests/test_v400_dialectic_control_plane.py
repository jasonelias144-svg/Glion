"""Unit tests for Brick 100: Glion v4.0.0 Dialectical Philosophy Control Plane (/dialectic, POST /dialectic/step) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import DialecticalPhilosophyEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV400DialecticControlPlane(unittest.TestCase):
    def test_v400_dialectic_endpoints_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            dialectic_summary=DialecticalPhilosophyEngine.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/dialectic", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["dialectic"]["turns_executed"], 6)

            req1 = urllib.request.Request(
                f"{url}/dialectic/step",
                data=json.dumps({"mode": "philosophical_partner", "reset": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req1, timeout=5) as resp:
                s1 = json.loads(resp.read().decode("utf-8"))

            req2 = urllib.request.Request(
                f"{url}/dialectic/step",
                data=json.dumps({"mode": "self_adversarial"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req2, timeout=5) as resp:
                s2 = json.loads(resp.read().decode("utf-8"))

            self.assertLess(s2["overreach"], s1["overreach"])
            self.assertGreater(s2["utility"], s1["utility"])
            self.assertEqual(s2["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "dialectic"]), 0)


if __name__ == "__main__":
    unittest.main()
