"""Unit tests for Brick 150: Glion v6.1.0 ALife Biosphere Control Plane & CLI."""
from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar.alife_biosphere_engine import ALifeBiosphereEngine
from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer


class TestV610ALifeBiosphereControlPlane(unittest.TestCase):
    def test_alife_biosphere_snapshot_and_cli(self) -> None:
        snap = ALifeBiosphereEngine.run_demo_snapshot("unit_alife_v610")
        self.assertEqual(snap["alife_subsystems_unified"], 5)
        self.assertGreaterEqual(snap["biosphere_integrity_b"], 0.99)
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 10)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "alife"]), 0)

    def test_control_plane_alife_endpoints(self) -> None:
        snap = ALifeBiosphereEngine.run_demo_snapshot("unit_http_alife")
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            alife_summary=snap,
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/alife", timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["alife"]["alife_subsystems_unified"], 5)
            self.assertTrue(data["alife"]["sqlite_cold_reopen_verified"])
        finally:
            server.stop()


if __name__ == "__main__":
    unittest.main()
