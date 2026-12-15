"""Unit tests for Brick 147: OrganismalMeiosisInheritanceEngine (Suite 164)."""
from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

from model_avatar.organismal_meiosis_inheritance_engine import (
    OrganismalMeiosisInheritanceEngine,
)


class TestOrganismalMeiosisInheritance(unittest.TestCase):
    def test_nondisjunction_rejection_and_syngamy_ploidy(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_test_meiosis_") as tmpdir:
            eng = OrganismalMeiosisInheritanceEngine(db_path=Path(tmpdir) / "meiosis.sqlite3", seed=147)
            try:
                ga_gen, gb_gen = eng._create_divergent_parent_genomes()
                org_a = eng.multicell_engine.grow_organism_from_zygote("p_a", ga_gen)
                org_b = eng.multicell_engine.grow_organism_from_zygote("p_b", gb_gen)
                gams_a = eng.perform_meiosis(org_a, ("e1", "e2"))
                gams_b = eng.perform_meiosis(org_b, ("e3", "e4"))

                # Valid syngamy restores 2n=8 and merges cultural engrams
                zyg, merged = eng.fuse_gametes_to_zygote(gams_a[0], gams_b[0], "z_test")
                self.assertEqual(zyg.ploidy(), 8)
                self.assertEqual(len(merged), 4)
                self.assertTrue(zyg.check_constitutional_centromeres()[0])

                # Non-disjunction gamete is rejected cleanly
                bad = copy.deepcopy(gams_a[0])
                bad.chromosomes.pop()
                with self.assertRaises(ValueError):
                    eng.fuse_gametes_to_zygote(bad, gams_b[0], "z_bad")
            finally:
                eng.close()

    def test_full_meiosis_suite_and_mullers_ratchet_escape(self) -> None:
        snap = OrganismalMeiosisInheritanceEngine.run_demo_snapshot()
        self.assertTrue(snap["mullers_ratchet_escaped"])
        self.assertTrue(snap["weismann_barrier_intact"])
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)
        self.assertGreater(snap["baldwin_dual_inheritance_score"], snap["f1_meiotic_mean_fitness"])


if __name__ == "__main__":
    unittest.main()
