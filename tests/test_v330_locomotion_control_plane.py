"""Unit test for Glion v3.3.0 Locomotion Control Plane (/locomotion, POST /locomotion/simulate) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import PlanarRobotPhysicsSim
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestLocomotionControlPlaneV33(unittest.TestCase):
    def test_locomotion_endpoints_and_cli(self) -> None:
        snap = PlanarRobotPhysicsSim.run_demo_snapshot()
        srv = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), port=0, locomotion_summary=snap)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/locomotion", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["locomotion"]["regimes_survived"], 4)
            self.assertFalse(data["locomotion"]["passive_baseline_survived"])

            req = urllib.request.Request(
                f"{url}/locomotion/simulate",
                data=json.dumps(
                    {
                        "regime_id": "lunar_hop",
                        "gravity": 1.62,
                        "friction_mu": 0.60,
                        "body_mass": 12.0,
                        "duration_s": 2.5,
                        "enable_controller": True,
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                sim_data = json.loads(resp.read().decode("utf-8"))
            self.assertTrue(sim_data["episode"]["survived_upright"])
            self.assertGreater(sim_data["episode"]["distance_x_m"], 1.0)
        finally:
            srv.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "locomotion"]), 0)


if __name__ == "__main__":
    unittest.main()
