"""Unit tests for Brick 272 (Suite 289): Glion[DocForge-LRL1Wave2Blocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl1_typed_dynamics_blocks_b271 import ORIGIN_DOCUMENT_LRL1
from doc_forge.lrl1_wave2_blocks_b272 import LRL1Wave2BlocksShell
from sim_env.lrl1_wave2_blocks_benchmark_b272 import run_lrl1_wave2_blocks_benchmark


class TestLRL1Wave2BlocksB272(unittest.TestCase):
    def test_cumulative_24_blocks_balanced_three_docs(self) -> None:
        shell = LRL1Wave2BlocksShell(seed=17)
        res = shell.run_lrl1_wave2_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 24)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 3)
        self.assertEqual(res.lrl1_total_blocks, 8)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-021", "BLOCK-022", "BLOCK-023", "BLOCK-024"),
        )
        lrl1_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL1)
        self.assertEqual(len(lrl1_recs), 8)
        self.assertEqual(
            [r.brick_name for r in lrl1_recs[4:]],
            [
                "meta_crucible_grammar_pruner",
                "meaning_energy_allocator",
                "adaptive_growth_curriculum_engine",
                "graded_causal_belief_updater",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl1_wave2_blocks_benchmark(live_lrl1_path=None)
        r2 = run_lrl1_wave2_blocks_benchmark(live_lrl1_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full24_resilience, r1.mean_stack20_resilience)
        self.assertGreater(r1.mean_stack20_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
