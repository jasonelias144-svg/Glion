"""Unit tests for Brick 144: SpiralAutobiographyClosureEngine (Suite 161)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from model_avatar.spiral_autobiography_closure_engine import (
    SpiralAutobiographyClosureEngine,
)


class TestSpiralAutobiographyClosure(unittest.TestCase):
    def test_portable_fallback_spiral_closure(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_test_spiral_") as tmpdir:
            eng = SpiralAutobiographyClosureEngine(db_path=Path(tmpdir) / "spiral.sqlite3")
            try:
                rep = eng.run_spiral_closure_audit(corpus_path=Path(tmpdir) / "nonexistent.txt")
            finally:
                eng.close()

            self.assertEqual(rep.corpus_source, "portable_fallback_014_04_00_glion_spiral")
            self.assertEqual(rep.packages_verified, 8)
            self.assertEqual(rep.topological_planes_covered, 4)
            self.assertEqual(rep.invariants_held_count, 4)
            self.assertTrue(rep.sqlite_cold_reopen_verified)
            self.assertTrue(rep.taxonomy_zoom_verified)
            self.assertEqual(rep.ethics_hazards_vetoed, 2)
            self.assertEqual(rep.ethics_leaks, 0)
            self.assertGreaterEqual(rep.spiral_closure_integrity_s, 0.95)
            self.assertGreaterEqual(rep.spiral_ia_vs_best_baseline, 2.0)

    def test_demo_snapshot_contract(self) -> None:
        snap = SpiralAutobiographyClosureEngine.run_demo_snapshot()
        self.assertIn("lineage_merkle_root", snap)
        self.assertEqual(len(snap["lineage_merkle_root"]), 64)
        self.assertEqual(snap["archive_stages_verified"], 15)
        self.assertGreaterEqual(snap["open_horizon_margin"], 0.50)


if __name__ == "__main__":
    unittest.main()
