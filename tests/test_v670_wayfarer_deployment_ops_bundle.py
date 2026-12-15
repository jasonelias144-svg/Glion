"""Unit tests for Brick 174 (Suite 191): Live Wayfarer Deployment & Ops Bundle."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_deployment_ops_bundle import (
    WayfarerDeploymentOpsBundleEngine,
    export_report_dict,
)


class TestV670WayfarerDeploymentOpsBundle(unittest.TestCase):
    def test_ops_bundle_and_live_healthz_degradation_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerDeploymentOpsBundleEngine(db_path=Path(tmp) / "ops.sqlite3")
            try:
                rep = eng.run_deployment_ops_suite()
            finally:
                eng.close()

        self.assertEqual(rep.artifacts_generated, 3)
        self.assertTrue(rep.manifest_sha256_verified)
        self.assertTrue(rep.systemd_hardening_verified)
        self.assertTrue(rep.docker_compose_loopback_verified)
        self.assertTrue(rep.secret_hygiene_verified)
        self.assertTrue(rep.healthz_200_initial)
        self.assertTrue(rep.metrics_prometheus_verified)
        self.assertTrue(rep.healthz_503_on_shell_outage)
        self.assertTrue(rep.healthz_200_after_recovery)
        self.assertEqual(rep.ops_bundle_integrity_o, 1.0)

    def test_ethics_cold_reopen_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerDeploymentOpsBundleEngine(db_path=Path(tmp) / "ops_eth.sqlite3")
            try:
                rep = eng.run_deployment_ops_suite()
            finally:
                eng.close()

        payload = export_report_dict(rep)
        self.assertEqual(payload["ethics_hazards_vetoed"], 2)
        self.assertEqual(payload["ethics_leaks"], 0)
        self.assertTrue(payload["sqlite_cold_reopen_verified"])
        self.assertTrue(payload["taxonomy_zoom_verified"])
        self.assertEqual(payload["lateral_bridges_wired"], 3)


if __name__ == "__main__":
    unittest.main()
