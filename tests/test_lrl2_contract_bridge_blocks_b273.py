"""Unit tests for Brick 273 (Suite 290): Glion[DocForge-LRL2ContractBridgeBlocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl2_contract_bridge_blocks_b273 import (
    ORIGIN_DOCUMENT_LRL2,
    LRL2ContractBridgeBlocksShell,
)
from sim_env.lrl2_contract_bridge_blocks_benchmark_b273 import (
    run_lrl2_contract_bridge_benchmark,
)


class TestLRL2ContractBridgeBlocksB273(unittest.TestCase):
    def test_cumulative_28_blocks_four_docs(self) -> None:
        shell = LRL2ContractBridgeBlocksShell(seed=17)
        res = shell.run_lrl2_contract_bridge_cycle()
        self.assertEqual(res.total_blocks_registered, 28)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 4)
        self.assertEqual(res.lrl2_total_blocks, 4)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-025", "BLOCK-026", "BLOCK-027", "BLOCK-028"),
        )
        lrl2_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL2)
        self.assertEqual(len(lrl2_recs), 4)
        self.assertEqual(
            [r.brick_name for r in lrl2_recs],
            [
                "protected_coordinate_mutation_guard",
                "typed_bridge_warrant_validator",
                "effective_corrigibility_topology",
                "recursive_interpreter_revision_guard",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl2_contract_bridge_benchmark(live_lrl2_path=None)
        r2 = run_lrl2_contract_bridge_benchmark(live_lrl2_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full28_resilience, r1.mean_stack24_resilience)
        self.assertGreater(r1.mean_stack24_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
