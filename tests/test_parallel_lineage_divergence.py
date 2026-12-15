"""Unit tests for Brick 138: ParallelLineageDivergenceEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    CANONICAL_FIVE_SEEDS,
    LATERAL_LINEAGE_BRIDGES,
    ParallelLineageDivergenceEngine,
)


class TestParallelLineageDivergenceEngine(unittest.TestCase):
    def test_constants(self) -> None:
        self.assertEqual(CANONICAL_FIVE_SEEDS, (7, 19, 36, 42, 99))
        self.assertEqual(len(LATERAL_LINEAGE_BRIDGES), 3)

    def test_portable_fallback_parallel_lineage(self) -> None:
        engine = ParallelLineageDivergenceEngine()
        try:
            rep = engine.run_parallel_lineage_session(
                use_real_file_if_present=False,
                session_id="test_brick138_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertGreaterEqual(rep.shared_outline_cosine_homology, 0.85)
        self.assertGreaterEqual(rep.full_spectrum_jsd_divergence, 0.04)
        self.assertGreaterEqual(rep.speciation_axis_gap, 0.55)
        self.assertEqual(rep.five_seed_count, 5)
        self.assertEqual(rep.five_seed_passed, 5)
        self.assertTrue(rep.five_seed_all_o1_bounded)
        self.assertTrue(rep.five_seed_all_bonsai_intact)
        self.assertEqual(rep.five_seed_mean_glion_anchor_retention, 1.0)
        self.assertGreater(rep.five_seed_mean_glion_anchor_retention, rep.five_seed_mean_fifo_anchor_retention)
        self.assertGreaterEqual(rep.utility_u_lineage, 0.99)
        self.assertGreaterEqual(rep.lineage_ia_vs_best_baseline, 2.00)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_lineage_verified)
        self.assertEqual(rep.lineage_integrity_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
