"""Unit tests for Brick 282 (Suite 299): Glion[DocForge-LRL6CrossEcosystemWave2]."""

from __future__ import annotations

import unittest

from doc_forge.lrl6_cross_ecosystem_wave1_b281 import ORIGIN_DOCUMENT_LRL6
from doc_forge.lrl6_cross_ecosystem_wave2_b282 import LRL6CrossEcosystemWave2Shell
from sim_env.earned_doubt_observatory_world_b282 import EarnedDoubtObservatoryWorld
from sim_env.lrl6_cross_ecosystem_wave2_benchmark_b282 import (
    run_lrl6_cross_ecosystem_wave2_benchmark,
)


class TestLRL6CrossEcosystemWave2B282(unittest.TestCase):
    def test_cumulative_72_blocks_12_lrl6_across_6_ecosystems(self) -> None:
        shell = LRL6CrossEcosystemWave2Shell(seed=17)
        res = shell.run_lrl6_wave2_blocks_cycle()
        self.assertEqual(res.total_blocks_registered, 72)
        self.assertEqual(res.new_blocks_registered, 6)
        self.assertEqual(res.distinct_origin_documents, 8)
        self.assertEqual(res.lrl6_total_blocks, 12)
        self.assertEqual(
            res.new_block_ids,
            ("BLOCK-067", "BLOCK-068", "BLOCK-069", "BLOCK-070", "BLOCK-071", "BLOCK-072"),
        )
        self.assertEqual(
            res.ecosystem_targets_covered,
            ("MycoNets", "MycoLink", "Glion", "NeuroMod", "ExistingWorlds", "NewWorld(EarnedDoubtObservatory)"),
        )
        lrl6_recs = shell.registry.by_origin(ORIGIN_DOCUMENT_LRL6)
        self.assertEqual(len(lrl6_recs), 12)
        self.assertEqual(
            [r.brick_name for r in lrl6_recs[6:]],
            [
                "myconet_earned_doubt_telemetry_router",
                "mycolink_transparent_translation_guard",
                "glion_provenance_no_silent_rewrite_gate",
                "neuromod_transcendable_education_trainer",
                "world_ethical_time_window_guard",
                "earned_doubt_observatory_world",
            ],
        )

    def test_observatory_world_and_benchmark_determinism(self) -> None:
        shell = LRL6CrossEcosystemWave2Shell(seed=42)
        shell.run_lrl6_wave2_blocks_cycle()
        world = EarnedDoubtObservatoryWorld(seed=42, num_cycles=12)
        base_hlth, base_locks, _ = world.run_observatory(block_fns=None)
        gov_hlth, gov_locks, _ = world.run_observatory(block_fns=shell.compiled_lrl6_wave2_blocks)
        self.assertGreater(gov_hlth, base_hlth + 0.55)
        self.assertLess(gov_locks, base_locks)

        r1 = run_lrl6_cross_ecosystem_wave2_benchmark(live_lrl6_path=None)
        r2 = run_lrl6_cross_ecosystem_wave2_benchmark(live_lrl6_path=None)
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.block_registry_sha256, r2.block_registry_sha256)
        self.assertGreater(r1.mean_full72_resilience, r1.mean_stack66_resilience)
        self.assertGreater(r1.mean_stack66_resilience, r1.mean_baseline_resilience)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
