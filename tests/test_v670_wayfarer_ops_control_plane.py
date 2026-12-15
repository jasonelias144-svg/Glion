"""Unit tests for Brick 176 (Suite 193): Glion v6.7.0 Wayfarer Ops & Resilience Control Plane."""
from __future__ import annotations

import json
import unittest
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.wayfarer_ops_resilience_suite_engine import WayfarerOpsResilienceSuiteEngine


class TestV670WayfarerOpsControlPlane(unittest.TestCase):
    def test_unified_wayfarer_ops_snapshot(self) -> None:
        snap = WayfarerOpsResilienceSuiteEngine.run_demo_snapshot(force_refresh=True)
        self.assertEqual(snap["version"], "6.7.0")
        self.assertEqual(snap["byzantine_faults_survived"], 5)
        self.assertEqual(snap["ops_artifacts_generated"], 3)
        self.assertTrue(snap["ops_healthz_503_on_outage"])
        self.assertTrue(snap["ops_healthz_200_recovered"])
        self.assertTrue(snap["dr_replay_sha256_bit_identical"])
        self.assertTrue(snap["dr_gen1_retired_409"])
        self.assertTrue(snap["dr_gen2_seam_rebound_302"])
        self.assertEqual(snap["total_ethics_hazards_vetoed"], 6)
        self.assertEqual(snap["total_ethics_leaks"], 0)
        self.assertGreaterEqual(snap["ops_resilience_integrity_p"], 0.99)

    def test_http_routes_and_cli_mode(self) -> None:
        snap = WayfarerOpsResilienceSuiteEngine.run_demo_snapshot()
        srv = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            wayfarer_ops_summary=snap,
        )
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/wayfarer-ops", timeout=15) as r:
                body = json.loads(r.read().decode("utf-8"))
                self.assertEqual(body["wayfarer_ops"]["byzantine_faults_survived"], 5)

            req = urllib.request.Request(
                f"{url}/wayfarer-ops/run",
                data=b"{}",
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as r2:
                body2 = json.loads(r2.read().decode("utf-8"))
                self.assertTrue(body2["wayfarer_ops"]["dr_gen2_seam_rebound_302"])
        finally:
            srv.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "wayfarer-ops"]), 0)


if __name__ == "__main__":
    unittest.main()
