"""Unit tests for Brick 269 (Suite 286): Glion[DocForge-LRLCadenceBlocks]."""

from __future__ import annotations

import unittest

from doc_forge.lrl_cadence_blocks_b269 import (
    ORIGIN_DOCUMENT_LRL,
    LRLCadenceBlocksShell,
)
from sim_env.lrl_cadence_blocks_benchmark_b269 import run_lrl_cadence_blocks_benchmark


class TestLRLCadenceBlocksB269(unittest.TestCase):
    def test_cumulative_12_blocks_and_origin_labels(self) -> None:
        shell = LRLCadenceBlocksShell(seed=17)
        res = shell.run_lrl_cadence_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 12)
        self.assertEqual(res.new_blocks_registered, 4)
        self.assertEqual(res.distinct_origin_documents, 2)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-009", "BLOCK-010", "BLOCK-011", "BLOCK-012"),
        )
        lrl_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL)
        self.assertEqual(len(lrl_recs), 4)
        self.assertEqual(
            [r.brick_name for r in lrl_recs],
            [
                "wrapper_morphology_modulator",
                "epistemic_zero_trust_gate",
                "context_metabolism_compactor",
                "release_dash_cycle_escaper",
            ],
        )

    def test_determinism_and_three_tier_lift(self) -> None:
        r1 = run_lrl_cadence_blocks_benchmark(live_lrl_path=None)
        r2 = run_lrl_cadence_blocks_benchmark(live_lrl_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full12_resilience, r1.mean_codex8_resilience)
        self.assertGreater(r1.mean_codex8_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
