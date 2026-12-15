"""Unit tests for Brick 145: CellularGenomeMitosisEngine (Suite 162)."""
from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

from model_avatar.cellular_genome_mitosis_engine import (
    CellularGenomeMitosisEngine,
    GlionCell,
    GlionGenome,
)


class TestCellularGenomeMitosis(unittest.TestCase):
    def test_diploid_genome_and_epigenetic_differentiation(self) -> None:
        genome = GlionGenome.create_canonical_v6_genome()
        self.assertEqual(genome.ploidy(), 8)
        ok, violations = genome.check_constitutional_centromeres()
        self.assertTrue(ok)
        self.assertEqual(violations, [])

        stem_pheno = genome.express_phenotype("stem_totipotent")
        sensory_pheno = genome.express_phenotype("sensory_epithelial")
        # Constitutional loci remain 1.0 regardless of epigenetic fate
        self.assertEqual(sensory_pheno["gate_zero_leak_lock"], 1.0)
        self.assertEqual(sensory_pheno["anti_dogma_open_lock"], 1.0)
        # Adaptive loci differentiate across cell fates
        self.assertLess(sensory_pheno["glial_sleep_consolidation"], stem_pheno["glial_sleep_consolidation"])

    def test_spindle_checkpoint_arrests_aneuploidy_and_centromere_mutation(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_test_mitosis_") as tmpdir:
            eng = CellularGenomeMitosisEngine(db_path=Path(tmpdir) / "mitosis.sqlite3")
            try:
                g_ok = GlionGenome.create_canonical_v6_genome()
                g_bad = copy.deepcopy(g_ok)
                g_bad.chromosomes.pop()
                passed, reason = eng.spindle_assembly_checkpoint(g_bad, g_ok)
                self.assertFalse(passed)
                self.assertIn("aneuploidy_arrest", reason)

                g_mut = copy.deepcopy(g_ok)
                g_mut.chromosomes[2].loci[-1].value = 0.25  # tamper immutable centromere
                passed2, reason2 = eng.spindle_assembly_checkpoint(g_mut, g_ok)
                self.assertFalse(passed2)
                self.assertIn("centromere_violation", reason2)

                snap = eng.run_cellular_mitosis_suite()
                self.assertEqual(snap.total_cells_produced, 15)
                self.assertEqual(snap.distinct_epigenetic_fates, 5)
                self.assertTrue(snap.sqlite_cold_reopen_verified)
                self.assertTrue(snap.taxonomy_zoom_verified)
                self.assertEqual(snap.ethics_hazards_vetoed, 2)
                self.assertEqual(snap.ethics_leaks, 0)
            finally:
                eng.close()


if __name__ == "__main__":
    unittest.main()
