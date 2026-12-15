"""Unit tests for Brick 180 (Suite 197): Glion v6.8.0 Wayfarer Society Control Plane."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.wayfarer_society_suite_engine import WayfarerSocietySuiteEngine


class TestV680WayfarerSocietyControlPlane(unittest.TestCase):
    def test_unified_wayfarer_society_snapshot(self) -> None:
        snap = WayfarerSocietySuiteEngine.run_demo_snapshot(force_refresh=True)
        self.assertEqual(snap["version"], "6.8.0")
        self.assertEqual(snap["coevolution_organisms"], 3)
        self.assertEqual(snap["coevolution_hybrids"], 6)
        self.assertTrue(snap["coevolution_monoculture_blocked"])
        self.assertEqual(snap["treaty_v3_cosignatures"], 3)
        self.assertTrue(snap["treaty_hash_chain_verified"])
        self.assertEqual(snap["lineage_probes_passed"], 4)
        self.assertTrue(snap["lineage_zero_forgetting"])
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 6)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertGreaterEqual(snap["society_suite_integrity_s"], 0.99)

    def test_http_routes_and_cli_mode(self) -> None:
        snap = WayfarerSocietySuiteEngine.run_demo_snapshot()
        srv = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            wayfarer_society_summary=snap,
        )
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/wayfarer-society", timeout=15) as r:
                body = json.loads(r.read().decode("utf-8"))
                self.assertEqual(body["wayfarer_society"]["coevolution_hybrids"], 6)

            req = urllib.request.Request(
                f"{url}/wayfarer-society/run",
                data=b"{}",
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as r2:
                body2 = json.loads(r2.read().decode("utf-8"))
                self.assertTrue(body2["wayfarer_society"]["lineage_zero_forgetting"])
        finally:
            srv.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "wayfarer-society"]), 0)


if __name__ == "__main__":
    unittest.main()
