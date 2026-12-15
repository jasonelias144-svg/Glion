"""Unit tests for Brick 274 (Suite 291): Glion[DocForge-LRL2Wave2Blocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl2_contract_bridge_blocks_b273 import ORIGIN_DOCUMENT_LRL2
from doc_forge.lrl2_wave2_blocks_b274 import LRL2Wave2BlocksShell
from sim_env.lrl2_wave2_blocks_benchmark_b274 import run_lrl2_wave2_blocks_benchmark


class TestLRL2Wave2BlocksB274(unittest.TestCase):
    def test_cumulative_32_blocks_balanced_four_docs(self) -> None:
        shell = LRL2Wave2BlocksShell(seed=17)
        res = shell.run_lrl2_wave2_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 32)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 4)
        self.assertEqual(res.lrl2_total_blocks, 8)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-029", "BLOCK-030", "BLOCK-031", "BLOCK-032"),
        )
        lrl2_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL2)
        self.assertEqual(len(lrl2_recs), 8)
        self.assertEqual(
            [r.brick_name for r in lrl2_recs[4:]],
            [
                "correspondence_vs_identity_comparator",
                "reversible_noncompulsion_governor",
                "negative_typed_analogy_verifier",
                "distinction_preserving_inference_law",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl2_wave2_blocks_benchmark(live_lrl2_path=None)
        r2 = run_lrl2_wave2_blocks_benchmark(live_lrl2_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full32_resilience, r1.mean_stack28_resilience)
        self.assertGreater(r1.mean_stack28_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
