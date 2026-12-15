"""Unit tests for Brick 146: MultiCellularOrganismEngine (Suite 163)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from model_avatar.multicellular_organism_engine import (
    CANONICAL_TISSUES,
    MultiCellularOrganismEngine,
)


class TestMultiCellularOrganism(unittest.TestCase):
    def test_embryogenesis_and_chemical_euler_stability(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_test_mc_") as tmpdir:
            eng = MultiCellularOrganismEngine(db_path=Path(tmpdir) / "mc.sqlite3")
            try:
                org = eng.grow_organism_from_zygote("glion_unit_test_org")
                self.assertEqual(org.total_cells(), 8)
                for tissue in CANONICAL_TISSUES:
                    self.assertGreaterEqual(len(org.tissues[tissue]), 1)
                self.assertTrue(org.chemical_field.check_euler_stability(0.5))
            finally:
                eng.close()

    def test_lifecycle_apoptosis_regeneration_and_sqlite_reopen(self) -> None:
        snap = MultiCellularOrganismEngine.run_demo_snapshot()
        self.assertEqual(snap["tissues_formed"], 5)
        self.assertEqual(snap["final_somatic_cells"], 8)
        self.assertEqual(snap["apoptosis_events"], 1)
        self.assertEqual(snap["regeneration_events"], 1)
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)
        self.assertGreaterEqual(snap["multicellular_integrity_o"], 0.95)


if __name__ == "__main__":
    unittest.main()
