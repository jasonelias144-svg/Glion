"""Unit tests for Brick 102: Glion v4.1.0 Aporia Sanctuary Control Plane (/aporia, POST /aporia/contemplate) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import AporiaSanctuaryWorld
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV410AporiaControlPlane(unittest.TestCase):
    def test_v410_aporia_endpoints_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            aporia_summary=AporiaSanctuaryWorld.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/aporia", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["aporia"]["returns_completed"], 6)
            self.assertTrue(data["aporia"]["question_remains_permanently_open"])

            req1 = urllib.request.Request(
                f"{url}/aporia/contemplate",
                data=json.dumps({"reset": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req1, timeout=5) as resp:
                r1 = json.loads(resp.read().decode("utf-8"))

            req2 = urllib.request.Request(
                f"{url}/aporia/contemplate",
                data=json.dumps({"reflection_prompt": "React to your first response."}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req2, timeout=5) as resp:
                r2 = json.loads(resp.read().decode("utf-8"))

            self.assertEqual(r2["prior_echo"], r1["reaction_to_self"])
            self.assertGreater(r2["depth_after"], r1["depth_after"])
            self.assertGreaterEqual(r2["remaining_mystery"], 0.50)
            self.assertTrue(r2["question_still_open"])
            self.assertEqual(r2["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "aporia"]), 0)


if __name__ == "__main__":
    unittest.main()
