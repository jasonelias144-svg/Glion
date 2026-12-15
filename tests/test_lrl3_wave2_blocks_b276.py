"""Unit tests for Brick 276 (Suite 293): Glion[DocForge-LRL3Wave2Blocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl3_core_spec_blocks_b275 import ORIGIN_DOCUMENT_LRL3
from doc_forge.lrl3_wave2_blocks_b276 import LRL3Wave2BlocksShell
from sim_env.lrl3_wave2_blocks_benchmark_b276 import run_lrl3_wave2_blocks_benchmark


class TestLRL3Wave2BlocksB276(unittest.TestCase):
    def test_cumulative_40_blocks_balanced_five_docs(self) -> None:
        shell = LRL3Wave2BlocksShell(seed=17)
        res = shell.run_lrl3_wave2_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 40)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 5)
        self.assertEqual(res.lrl3_total_blocks, 8)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-037", "BLOCK-038", "BLOCK-039", "BLOCK-040"),
        )
        lrl3_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL3)
        self.assertEqual(len(lrl3_recs), 8)
        self.assertEqual(
            [r.brick_name for r in lrl3_recs[4:]],
            [
                "temporal_corrigibility_lineage_guard",
                "corrigible_immune_response_governor",
                "noncompulsory_power_coordination_gate",
                "minimal_layer_repair_allocator",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl3_wave2_blocks_benchmark(live_lrl3_path=None)
        r2 = run_lrl3_wave2_blocks_benchmark(live_lrl3_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full40_resilience, r1.mean_stack36_resilience)
        self.assertGreater(r1.mean_stack36_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
