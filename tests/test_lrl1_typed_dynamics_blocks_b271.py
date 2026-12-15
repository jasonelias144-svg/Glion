"""Unit tests for Brick 271 (Suite 288): Glion[DocForge-LRL1TypedDynamicsBlocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl1_typed_dynamics_blocks_b271 import (
    ORIGIN_DOCUMENT_LRL1,
    LRL1TypedDynamicsBlocksShell,
)
from sim_env.lrl1_typed_dynamics_blocks_benchmark_b271 import run_lrl1_typed_dynamics_benchmark


class TestLRL1TypedDynamicsBlocksB271(unittest.TestCase):
    def test_cumulative_20_blocks_across_three_docs(self) -> None:
        shell = LRL1TypedDynamicsBlocksShell(seed=17)
        res = shell.run_lrl1_typed_dynamics_cycle()
        self.assertEqual(res.total_blocks_registered, 20)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 3)
        self.assertEqual(res.lrl1_total_blocks, 4)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-017", "BLOCK-018", "BLOCK-019", "BLOCK-020"),
        )
        lrl1_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL1)
        self.assertEqual(len(lrl1_recs), 4)
        self.assertEqual(
            [r.brick_name for r in lrl1_recs],
            [
                "air_gap_deliberative_interlock",
                "agency_preservation_scorer",
                "typed_relation_predication_guard",
                "hysteretic_wrapper_transfer",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl1_typed_dynamics_benchmark(live_lrl1_path=None)
        r2 = run_lrl1_typed_dynamics_benchmark(live_lrl1_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full20_resilience, r1.mean_stack16_resilience)
        self.assertGreater(r1.mean_stack16_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
