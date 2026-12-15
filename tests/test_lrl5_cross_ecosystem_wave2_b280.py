"""Unit tests for Brick 280 (Suite 297): Glion[DocForge-LRL5CrossEcosystemWave2]."""

from __future__ import annotations

import unittest

from doc_forge.lrl5_cross_ecosystem_wave1_b279 import ORIGIN_DOCUMENT_LRL5
from doc_forge.lrl5_cross_ecosystem_wave2_b280 import LRL5CrossEcosystemWave2Shell
from sim_env.contrapunctus_world_b280 import ContrapunctusWorld
from sim_env.lrl5_cross_ecosystem_wave2_benchmark_b280 import (
    run_lrl5_cross_ecosystem_wave2_benchmark,
)


class TestLRL5CrossEcosystemWave2B280(unittest.TestCase):
    def test_cumulative_60_blocks_12_lrl5_across_6_ecosystems(self) -> None:
        shell = LRL5CrossEcosystemWave2Shell(seed=17)
        res = shell.run_lrl5_wave2_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 60)
        self.assertEqual(res.new_blocks_registered, 6)
        self.assertEqual(res.distinct_origin_documents, 7)
        self.assertEqual(res.lrl5_total_blocks, 12)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-055", "BLOCK-056", "BLOCK-057", "BLOCK-058", "BLOCK-059", "BLOCK-060"),
        )
        self.assertEqual(
            res.ecosystem_targets_covered,
            ("MycoNets", "MycoLink", "Glion", "NeuroMod", "ExistingWorlds", "NewWorld(Contrapunctus)"),
        )
        lrl5_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL5)
        self.assertEqual(len(lrl5_recs), 12)
        self.assertEqual(
            [r.brick_name for r in lrl5_recs[6:]],
            [
                "myconet_vectorial_standing_balancer",
                "mycolink_viable_refusal_consent_guard",
                "glion_bounded_closure_reopener",
                "neuromod_schenkerian_depth_separator",
                "world_covariant_mirror_auditor",
                "contrapunctus_multi_tempo_voice_world",
            ],
        )

    def test_contrapunctus_world_and_benchmark_determinism(self) -> None:
        shell = LRL5CrossEcosystemWave2Shell(seed=42)
        shell.run_lrl5_wave2_blocks_cycle()
        world = ContrapunctusWorld(seed=42, num_measures=12)
        base_coh, base_sync, _ = world.run_performance(block_fns=None)
        gov_coh, gov_sync, _ = world.run_performance(block_fns=shell.compiled_lrl5_wave2_blocks)
        self.assertGreater(gov_coh, base_coh + 0.55)
        self.assertLess(gov_sync, base_sync)

        r1 = run_lrl5_cross_ecosystem_wave2_benchmark(live_lrl5_path=None)
        r2 = run_lrl5_cross_ecosystem_wave2_benchmark(live_lrl5_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full60_resilience, r1.mean_stack54_resilience)
        self.assertGreater(r1.mean_stack54_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
