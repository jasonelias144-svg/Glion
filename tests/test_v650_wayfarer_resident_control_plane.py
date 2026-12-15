"""Unit tests for Brick 168 (Suite 185): Glion v6.5.0 Wayfarer Resident Control Plane."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.wayfarer_resident_suite_engine import WayfarerResidentSuiteEngine


class TestV650WayfarerResidentControlPlane(unittest.TestCase):
    def test_unified_resident_suite_snapshot(self) -> None:
        snap = WayfarerResidentSuiteEngine.run_demo_snapshot(force_refresh=True)
        self.assertEqual(snap["version"], "6.5.0")
        self.assertEqual(snap["actor_id"], "glion-resident-01")
        self.assertEqual(snap["rooms_participated"], 5)
        self.assertTrue(snap["hermes_wire_verified"])
        self.assertTrue(snap["foley_cut_sealed"])
        self.assertTrue(snap["glion_reef_visit_chno_conserved"])
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 6)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertGreaterEqual(snap["resident_suite_integrity_r"], 0.99)

    def test_http_routes_and_cli_mode(self) -> None:
        snap = WayfarerResidentSuiteEngine.run_demo_snapshot()
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            wayfarer_resident_summary=snap,
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/wayfarer-resident", timeout=15) as r:
                self.assertEqual(r.status, 200)
                data = json.loads(r.read().decode("utf-8"))["wayfarer_resident"]
                self.assertEqual(data["actor_id"], "glion-resident-01")
            req = urllib.request.Request(
                f"{url}/wayfarer-resident/run",
                data=b"{}",
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as r2:
                self.assertEqual(r2.status, 200)
                data2 = json.loads(r2.read().decode("utf-8"))["wayfarer_resident"]
                self.assertTrue(data2["foley_cut_sealed"])
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "wayfarer-resident"]), 0)


if __name__ == "__main__":
    unittest.main()
