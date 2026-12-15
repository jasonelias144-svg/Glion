"""Unit tests for Brick 281 (Suite 298): Glion[DocForge-LRL6CrossEcosystemWave1]."""

from __future__ import annotations

import unittest

from doc_forge.lrl6_cross_ecosystem_wave1_b281 import (
    ORIGIN_DOCUMENT_LRL6,
    LRL6CrossEcosystemWave1Shell,
)
from sim_env.generative_peace_world_b281 import GenerativePeaceWorld
from sim_env.lrl6_cross_ecosystem_benchmark_b281 import (
    run_lrl6_cross_ecosystem_wave1_benchmark,
)


class TestLRL6CrossEcosystemWave1B281(unittest.TestCase):
    def test_cumulative_66_blocks_8_docs_across_6_ecosystems(self) -> None:
        shell = LRL6CrossEcosystemWave1Shell(seed=17)
        res = shell.run_lrl6_wave1_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 66)
        self.assertEqual(res.new_blocks_registered, 6)
        self.assertEqual(res.distinct_origin_documents, 8)
        self.assertEqual(res.lrl6_total_blocks, 6)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-061", "BLOCK-062", "BLOCK-063", "BLOCK-064", "BLOCK-065", "BLOCK-066"),
        )
        self.assertEqual(
            res.ecosystem_targets_covered,
            ("MycoNets", "MycoLink", "Glion", "NeuroMod", "ExistingWorlds", "NewWorld(GenerativePeace)"),
        )
        lrl6_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL6)
        self.assertEqual(len(lrl6_recs), 6)
        self.assertEqual(
            [r.brick_name for r in lrl6_recs],
            [
                "myconet_anti_amnesia_provenance_router",
                "mycolink_mutual_intelligibility_bridge",
                "glion_corrective_reserve_maintainer",
                "neuromod_temporal_counterpoint_scaffold",
                "world_constitutional_separation_auditor",
                "generative_peace_conflict_generator_world",
            ],
        )

    def test_generative_peace_world_and_benchmark_determinism(self) -> None:
        shell = LRL6CrossEcosystemWave1Shell(seed=42)
        shell.run_lrl6_wave1_blocks_cycle()
        world = GenerativePeaceWorld(seed=42, num_epochs=12)
        base_stab, base_rel, _ = world.run_commons(block_fns=None)
        gov_stab, gov_rel, _ = world.run_commons(block_fns=shell.compiled_lrl6_wave1_blocks)
        self.assertGreater(gov_stab, base_stab + 0.55)
        self.assertLess(gov_rel, base_rel)

        r1 = run_lrl6_cross_ecosystem_wave1_benchmark(live_lrl6_path=None)
        r2 = run_lrl6_cross_ecosystem_wave1_benchmark(live_lrl6_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full66_resilience, r1.mean_stack60_resilience)
        self.assertGreater(r1.mean_stack60_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
