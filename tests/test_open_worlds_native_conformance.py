"""Unit tests for Brick 158 — Native RFC 8032 Ed25519 WCP/0.4 Conformance."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.open_worlds_native_conformance import (
    OpenWorldsNativeEd25519ConformanceEngine,
)


class TestOpenWorldsNativeEd25519Conformance(unittest.TestCase):
    def test_rfc8032_vectors_and_asymmetric_conformance(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_unit_b158_") as tmpdir:
            eng = OpenWorldsNativeEd25519ConformanceEngine(db_path=Path(tmpdir) / "ed.sqlite3")
            try:
                rep = eng.run_native_conformance_suite()
            finally:
                eng.close()

            self.assertEqual(rep.rfc8032_test_vectors_passed, 2)
            self.assertTrue(rep.weak_torsion_key_rejected)
            self.assertEqual(rep.worlds_ed25519_conformant, 4)
            self.assertEqual(rep.asymmetric_passport_stamps, 12)
            self.assertTrue(rep.asymmetric_passport_verified)
            self.assertTrue(rep.ed25519_succession_verified)
            self.assertTrue(rep.tampered_signature_rejected)
            self.assertGreaterEqual(rep.native_ed25519_integrity_n, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        snap = OpenWorldsNativeEd25519ConformanceEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["lateral_bridges_wired"], 3)
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
