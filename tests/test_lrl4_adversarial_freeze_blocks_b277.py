"""Unit tests for Brick 277 (Suite 294): Glion[DocForge-LRL4AdversarialFreezeBlocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl4_adversarial_freeze_blocks_b277 import (
    ORIGIN_DOCUMENT_LRL4,
    LRL4AdversarialFreezeBlocksShell,
)
from sim_env.lrl4_adversarial_freeze_blocks_benchmark_b277 import (
    run_lrl4_adversarial_freeze_blocks_benchmark,
)


class TestLRL4AdversarialFreezeBlocksB277(unittest.TestCase):
    def test_cumulative_44_blocks_six_docs(self) -> None:
        shell = LRL4AdversarialFreezeBlocksShell(seed=17)
        res = shell.run_lrl4_adversarial_freeze_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 44)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 6)
        self.assertEqual(res.lrl4_total_blocks, 4)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-041", "BLOCK-042", "BLOCK-043", "BLOCK-044"),
        )
        lrl4_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL4)
        self.assertEqual(len(lrl4_recs), 4)
        self.assertEqual(
            [r.brick_name for r in lrl4_recs],
            [
                "mutual_defeatability_steward_guard",
                "deployment_governance_conformance_gate",
                "shared_blindness_convergence_auditor",
                "non_self_authoring_evidence_firewall",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl4_adversarial_freeze_blocks_benchmark(live_lrl4_path=None)
        r2 = run_lrl4_adversarial_freeze_blocks_benchmark(live_lrl4_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full44_resilience, r1.mean_stack40_resilience)
        self.assertGreater(r1.mean_stack40_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
