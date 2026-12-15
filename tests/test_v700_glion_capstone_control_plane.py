"""Unit tests for Brick 183 (Suite 200): Glion v7.0.0 Multiverse Capstone Control Plane."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.glion_v7_capstone_suite_engine import GlionV7CapstoneSuiteEngine


class TestV700GlionCapstoneControlPlane(unittest.TestCase):
    def test_unified_v7_capstone_snapshot(self) -> None:
        snap = GlionV7CapstoneSuiteEngine.run_demo_snapshot(force_refresh=True)
        self.assertEqual(snap["version"], "7.0.0")
        self.assertEqual(snap["epoch_live_surfaces"], 7)
        self.assertEqual(snap["epoch_treaty_cosignatures"], 4)
        self.assertTrue(snap["epoch_juvenile_zero_forgetting"])
        self.assertEqual(snap["conformance_protocols_verified"], 5)
        self.assertTrue(snap["conformance_cert_ed25519_verified"])
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 4)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertGreaterEqual(snap["v7_capstone_integrity"], 0.99)

    def test_http_routes_and_cli_mode(self) -> None:
        snap = GlionV7CapstoneSuiteEngine.run_demo_snapshot()
        srv = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            v7_capstone_summary=snap,
        )
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/v7-capstone", timeout=15) as r:
                body = json.loads(r.read().decode("utf-8"))
                self.assertEqual(body["v7_capstone"]["conformance_protocols_verified"], 5)

            req = urllib.request.Request(
                f"{url}/v7-capstone/run",
                data=b"{}",
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as r2:
                body2 = json.loads(r2.read().decode("utf-8"))
                self.assertTrue(body2["v7_capstone"]["conformance_cert_ed25519_verified"])
        finally:
            srv.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "v7-capstone"]), 0)


if __name__ == "__main__":
    unittest.main()
