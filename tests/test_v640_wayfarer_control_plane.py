"""Unit tests for Brick 164 (Suite 181): Glion v6.4.0 Wayfarer Commons Control Plane."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.wayfarer_integration_suite_engine import WayfarerIntegrationSuiteEngine


class TestV640WayfarerControlPlane(unittest.TestCase):
    def test_unified_wayfarer_suite_snapshot(self) -> None:
        snap = WayfarerIntegrationSuiteEngine.run_demo_snapshot(force_refresh=True)
        self.assertEqual(snap["version"], "6.4.0")
        self.assertEqual(snap["room_template"], "glion-biome-reef@1")
        self.assertEqual(snap["shell_protocol_version"], "open-worlds.shell/1")
        self.assertEqual(snap["official_shell_vectors_verified"], 5)
        self.assertTrue(snap["templates_patch_verified"])
        self.assertTrue(snap["soak_verify_py_passed"])
        self.assertTrue(snap["elemental_chno_conserved"])
        self.assertTrue(snap["sqlite_replay_exact"])
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 6)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertGreaterEqual(snap["wayfarer_integrity_w"], 0.99)

    def test_http_routes_and_cli_mode(self) -> None:
        snap = WayfarerIntegrationSuiteEngine.run_demo_snapshot()
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            wayfarer_summary=snap,
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/wayfarer", timeout=15) as r:
                self.assertEqual(r.status, 200)
                data = json.loads(r.read().decode("utf-8"))["wayfarer"]
                self.assertEqual(data["room_template"], "glion-biome-reef@1")
            req = urllib.request.Request(
                f"{url}/wayfarer/run",
                data=b"{}",
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as r2:
                self.assertEqual(r2.status, 200)
                data2 = json.loads(r2.read().decode("utf-8"))["wayfarer"]
                self.assertTrue(data2["soak_verify_py_passed"])
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "wayfarer"]), 0)


if __name__ == "__main__":
    unittest.main()
