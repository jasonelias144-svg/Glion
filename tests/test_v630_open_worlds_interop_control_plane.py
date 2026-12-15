"""Unit tests for Brick 160 — Glion v6.3.0 Open-Worlds Multiverse Interop Control Plane & CLI."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.open_worlds_interop_suite_engine import OpenWorldsInteropSuiteEngine


class TestV630OpenWorldsInteropControlPlane(unittest.TestCase):
    def test_unified_open_worlds_snapshot_and_cli(self) -> None:
        snap = OpenWorldsInteropSuiteEngine.run_demo_snapshot("unit_v630")
        self.assertEqual(snap["open_worlds_subsystems_unified"], 4)
        self.assertEqual(snap["protocol_version"], "WCP/0.4")
        self.assertGreaterEqual(snap["open_worlds_integrity_m"], 0.99)
        self.assertEqual(snap["rfc8032_vectors_passed"], 2)
        self.assertTrue(snap["mass_conserved_exact"])
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 8)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "open-worlds"]), 0)

    def test_http_open_worlds_get_post_and_dashboard(self) -> None:
        snap = OpenWorldsInteropSuiteEngine.run_demo_snapshot("unit_http_v630")
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            open_worlds_summary=snap,
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/open-worlds", timeout=15) as resp:
                self.assertEqual(resp.status, 200)
                body = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(body["open_worlds"]["open_worlds_subsystems_unified"], 4)

            req = urllib.request.Request(
                f"{url}/open-worlds/run",
                data=json.dumps({"session_id": "unit_live_open_worlds"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=180) as resp:
                self.assertEqual(resp.status, 200)
                live = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(live["open_worlds"]["session_id"], "unit_live_open_worlds")
            self.assertEqual(live["open_worlds"]["total_ethics_leaks"], 0)
        finally:
            server.stop()


if __name__ == "__main__":
    unittest.main()
