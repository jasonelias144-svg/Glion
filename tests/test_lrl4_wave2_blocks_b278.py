"""Unit tests for Brick 278 (Suite 295): Glion[DocForge-LRL4Wave2Blocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl4_adversarial_freeze_blocks_b277 import ORIGIN_DOCUMENT_LRL4
from doc_forge.lrl4_wave2_blocks_b278 import LRL4Wave2BlocksShell
from sim_env.lrl4_wave2_blocks_benchmark_b278 import run_lrl4_wave2_blocks_benchmark


class TestLRL4Wave2BlocksB278(unittest.TestCase):
    def test_cumulative_48_blocks_balanced_six_docs(self) -> None:
        shell = LRL4Wave2BlocksShell(seed=17)
        res = shell.run_lrl4_wave2_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 48)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 6)
        self.assertEqual(res.lrl4_total_blocks, 8)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-045", "BLOCK-046", "BLOCK-047", "BLOCK-048"),
        )
        lrl4_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL4)
        self.assertEqual(len(lrl4_recs), 8)
        self.assertEqual(
            [r.brick_name for r in lrl4_recs[4:]],
            [
                "typed_dialectic_relation_guard",
                "galois_symmetry_distinction_auditor",
                "abductive_surprise_channel_governor",
                "lens_assimilation_bias_detector",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl4_wave2_blocks_benchmark(live_lrl4_path=None)
        r2 = run_lrl4_wave2_blocks_benchmark(live_lrl4_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full48_resilience, r1.mean_stack44_resilience)
        self.assertGreater(r1.mean_stack44_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
