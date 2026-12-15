"""Unit test for Glion v3.5.0 Stained-Glass Sphere World Control Plane (/sphere-world, POST /sphere-world/act) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import StainedGlassSphereWorld
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestSphereWorldControlPlaneV35(unittest.TestCase):
    def test_sphere_world_endpoints_and_cli(self) -> None:
        snap = StainedGlassSphereWorld.run_demo_snapshot()
        srv = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), port=0, sphere_world_summary=snap)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/sphere-world", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["sphere_world"]["distinct_projections_emitted"], 5)

            req = urllib.request.Request(
                f"{url}/sphere-world/act",
                data=json.dumps(
                    {
                        "target_location": "chat_room_philosophy",
                        "tet_euler_rad": [0.20, 0.15, 0.10],
                        "light_intensity": 0.94,
                        "channel": "chat_text",
                        "message": "Hello from the glowing sphere.",
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                act = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(act["location_id"], "chat_room_philosophy")
            self.assertTrue(act["projection"]["hex_color"].startswith("#"))
        finally:
            srv.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "sphere-world"]), 0)


if __name__ == "__main__":
    unittest.main()
