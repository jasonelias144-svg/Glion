"""Unit test for Glion v3.6.0 Multi-Sphere Social Control Plane (/social-spheres, POST /social-spheres/rendezvous) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import MultiSphereSocialWorld
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestSocialSpheresControlPlaneV36(unittest.TestCase):
    def test_social_spheres_endpoints_and_cli(self) -> None:
        snap = MultiSphereSocialWorld.run_demo_snapshot()
        srv = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), port=0, social_spheres_summary=snap)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/social-spheres", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["social_spheres"]["peer_count"], 3)

            req = urllib.request.Request(
                f"{url}/social-spheres/rendezvous",
                data=json.dumps({"location_id": "music_conservatory", "target_face": 1}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                rdv = json.loads(resp.read().decode("utf-8"))
            self.assertGreater(rdv["resonance"], 0.98)
            self.assertEqual(rdv["optical_decode_accuracy"], 1.0)
        finally:
            srv.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "social-spheres"]), 0)


if __name__ == "__main__":
    unittest.main()
