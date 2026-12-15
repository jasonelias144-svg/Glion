"""Unit tests for Brick 270 (Suite 287): Glion[DocForge-LRLWave2Blocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl_cadence_blocks_b269 import ORIGIN_DOCUMENT_LRL
from doc_forge.lrl_wave2_blocks_b270 import LRLWave2BlocksShell
from sim_env.lrl_wave2_blocks_benchmark_b270 import run_lrl_wave2_blocks_benchmark


class TestLRLWave2BlocksB270(unittest.TestCase):
    def test_cumulative_16_blocks_balanced_two_docs(self) -> None:
        shell = LRLWave2BlocksShell(seed=17)
        res = shell.run_lrl_wave2_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 16)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 2)
        self.assertEqual(res.lrl_total_blocks, 8)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-013", "BLOCK-014", "BLOCK-015", "BLOCK-016"),
        )
        lrl_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL)
        self.assertEqual(len(lrl_recs), 8)
        self.assertEqual(
            [r.brick_name for r in lrl_recs[4:]],
            [
                "dissent_loyalty_separator",
                "depth_revision_threshold_gate",
                "trajectory_invariant_synthesizer",
                "anti_suppression_rebound_guard",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl_wave2_blocks_benchmark(live_lrl_path=None)
        r2 = run_lrl_wave2_blocks_benchmark(live_lrl_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full16_resilience, r1.mean_stack12_resilience)
        self.assertGreater(r1.mean_stack12_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
