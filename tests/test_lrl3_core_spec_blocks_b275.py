"""Unit tests for Brick 275 (Suite 292): Glion[DocForge-LRL3CoreSpecBlocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl3_core_spec_blocks_b275 import (
    ORIGIN_DOCUMENT_LRL3,
    LRL3CoreSpecBlocksShell,
)
from sim_env.lrl3_core_spec_blocks_benchmark_b275 import run_lrl3_core_spec_blocks_benchmark


class TestLRL3CoreSpecBlocksB275(unittest.TestCase):
    def test_cumulative_36_blocks_five_docs(self) -> None:
        shell = LRL3CoreSpecBlocksShell(seed=17)
        res = shell.run_lrl3_core_spec_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 36)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 5)
        self.assertEqual(res.lrl3_total_blocks, 4)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-033", "BLOCK-034", "BLOCK-035", "BLOCK-036"),
        )
        lrl3_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL3)
        self.assertEqual(len(lrl3_recs), 4)
        self.assertEqual(
            [r.brick_name for r in lrl3_recs],
            [
                "recursive_appeal_preservation_gate",
                "endogenous_self_validation_detector",
                "mandate_conflict_reconciliation_gate",
                "founder_steward_immunity_firewall",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl3_core_spec_blocks_benchmark(live_lrl3_path=None)
        r2 = run_lrl3_core_spec_blocks_benchmark(live_lrl3_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full36_resilience, r1.mean_stack32_resilience)
        self.assertGreater(r1.mean_stack32_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
