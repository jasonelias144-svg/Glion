"""Unit tests for Brick 279 (Suite 296): Glion[DocForge-LRL5CrossEcosystemWave1]."""

from __future__ import annotations

import unittest

from doc_forge.lrl5_cross_ecosystem_wave1_b279 import (
    ORIGIN_DOCUMENT_LRL5,
    LRL5CrossEcosystemWave1Shell,
)
from sim_env.lrl5_cross_ecosystem_benchmark_b279 import run_lrl5_cross_ecosystem_benchmark
from sim_env.polyphonic_polis_world_b279 import PolyphonicPolisWorld


class TestLRL5CrossEcosystemWave1B279(unittest.TestCase):
    def test_cumulative_54_blocks_across_7_docs_and_6_ecosystems(self) -> None:
        shell = LRL5CrossEcosystemWave1Shell(seed=17)
        res = shell.run_lrl5_wave1_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 54)
        self.assertEqual(res.new_blocks_registered, 6)
        self.assertEqual(res.distinct_origin_documents, 7)
        self.assertEqual(res.lrl5_total_blocks, 6)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-049", "BLOCK-050", "BLOCK-051", "BLOCK-052", "BLOCK-053", "BLOCK-054"),
        )
        self.assertEqual(
            res.ecosystem_targets_covered,
            ("MycoNets", "MycoLink", "Glion", "NeuroMod", "ExistingWorlds", "NewWorld(PolyphonicPolis)"),
        )
        lrl5_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL5)
        self.assertEqual(len(lrl5_recs), 6)
        self.assertEqual(
            [r.brick_name for r in lrl5_recs],
            [
                "myconet_polycentric_authority_router",
                "mycolink_independent_correction_channel",
                "glion_open_ontology_generator_guard",
                "neuromod_affective_polyphony_modulator",
                "world_corrigible_scopeband_evaluator",
                "polyphonic_polis_tragic_latency_world",
            ],
        )

    def test_polis_world_and_benchmark_determinism(self) -> None:
        shell = LRL5CrossEcosystemWave1Shell(seed=42)
        shell.run_lrl5_wave1_blocks_cycle()
        polis = PolyphonicPolisWorld(seed=42, num_ticks=12)
        base_int, base_tragic, _ = polis.run_episode(block_fns=None)
        gov_int, gov_tragic, _ = polis.run_episode(block_fns=shell.compiled_lrl5_wave1_blocks)
        self.assertGreater(gov_int, base_int + 0.55)
        self.assertLess(gov_tragic, base_tragic)

        r1 = run_lrl5_cross_ecosystem_benchmark(live_lrl5_path=None)
        r2 = run_lrl5_cross_ecosystem_benchmark(live_lrl5_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full54_resilience, r1.mean_stack48_resilience)
        self.assertGreater(r1.mean_stack48_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
