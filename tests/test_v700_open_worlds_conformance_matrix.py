"""Unit tests for Brick 182 (Suite 199): Cross-Protocol Open-Worlds Conformance Matrix."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.open_worlds_conformance_matrix import (
    OpenWorldsConformanceMatrixEngine,
    export_report_dict,
)


class TestV700OpenWorldsConformanceMatrix(unittest.TestCase):
    def test_five_protocol_conformance_and_certificate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = OpenWorldsConformanceMatrixEngine(db_path=Path(tmp) / "conf.sqlite3")
            try:
                rep = eng.run_conformance_matrix()
            finally:
                eng.close()

        self.assertEqual(rep.protocols_verified_count, 5)
        self.assertEqual(rep.wcp04_rfc8032_vectors_passed, 2)
        self.assertTrue(rep.wcp04_weak_torsion_rejected)
        self.assertEqual(rep.shell1_official_vectors_passed, 5)
        self.assertTrue(rep.shell1_live_302_and_422_verified)
        self.assertTrue(rep.admin_cabin_403_200_409_verified)
        self.assertTrue(rep.world_visits_replay_and_chno_verified)
        self.assertTrue(rep.observed_edition_verify_py_verified)
        self.assertTrue(rep.certificate_ed25519_verified)
        self.assertTrue(rep.certificate_tamper_rejected)
        self.assertEqual(rep.conformance_integrity_k, 1.0)

    def test_ethics_cold_reopen_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = OpenWorldsConformanceMatrixEngine(db_path=Path(tmp) / "conf_eth.sqlite3")
            try:
                rep = eng.run_conformance_matrix()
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
