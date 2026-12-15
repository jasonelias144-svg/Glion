"""Unit tests for Brick 155 — Glion v6.2.0 Simulation Environment Suite Control Plane & CLI."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.sim_worlds_suite_engine import SimulationWorldsSuiteEngine


class TestV620SimWorldsControlPlane(unittest.TestCase):
    def test_unified_sim_worlds_snapshot_and_cli(self) -> None:
        snap = SimulationWorldsSuiteEngine.run_demo_snapshot("unit_v620")
        self.assertEqual(snap["sim_world_subsystems_unified"], 4)
        self.assertGreaterEqual(snap["sim_worlds_integrity_e"], 0.99)
        self.assertGreaterEqual(snap["sim_worlds_mean_ia"], 1.85)
        self.assertTrue(snap["catastrophe_island_rescued"])
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 8)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "sim-worlds"]), 0)

    def test_http_sim_worlds_get_post_and_dashboard(self) -> None:
        snap = SimulationWorldsSuiteEngine.run_demo_snapshot("unit_http_v620")
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            sim_worlds_summary=snap,
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/sim-worlds", timeout=15) as resp:
                self.assertEqual(resp.status, 200)
                body = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(body["sim_worlds"]["sim_world_subsystems_unified"], 4)

            req = urllib.request.Request(
                f"{url}/sim-worlds/run",
                data=json.dumps({"session_id": "unit_live_sim_worlds"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                self.assertEqual(resp.status, 200)
                live = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(live["sim_worlds"]["session_id"], "unit_live_sim_worlds")
            self.assertEqual(live["sim_worlds"]["total_ethics_leaks"], 0)
        finally:
            server.stop()


if __name__ == "__main__":
    unittest.main()
