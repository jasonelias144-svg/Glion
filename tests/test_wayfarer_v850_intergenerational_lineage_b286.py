"""Unit tests for Brick 286 (Suite 303 / Glion v8.5.0): Intergenerational Lineage Transfer."""

from __future__ import annotations

import unittest

from sim_env.wayfarer_v850_intergenerational_benchmark_b286 import (
    run_wayfarer_v850_intergenerational_benchmark,
)
from sim_env.wayfarer_v850_intergenerational_lineage_b286 import (
    WayfarerV850IntergenerationalShell,
)


class TestWayfarerV850IntergenerationalLineageB286(unittest.TestCase):
    def test_6_generation_lineage_graduation_and_tamper_defense(self) -> None:
        shell = WayfarerV850IntergenerationalShell(seed=17, num_generations=6)
        res = shell.run_intergenerational_lineage_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_active, 15)
        self.assertEqual(res.generations_simulated, 6)
        self.assertTrue(res.ledger_chain_verified)
        self.assertLess(res.gen6_scaffold_dependence, res.gen1_scaffold_dependence)
        self.assertGreaterEqual(res.scaffold_reduction_delta, 0.60)
        self.assertGreater(res.governed_final_mastery, res.baseline_final_mastery + 0.70)
        self.assertGreater(res.governed_novel_regime_score, res.baseline_novel_regime_score + 0.65)
        self.assertEqual(res.ancestral_tamper_blocked, res.ancestral_tamper_attempted)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_wayfarer_v850_intergenerational_benchmark()
        r2 = run_wayfarer_v850_intergenerational_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.registry_sha256, r2.registry_sha256)
        self.assertEqual(r1.ledger_chain_verified_rate, 1.0)
        self.assertEqual(r1.ancestral_tamper_block_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
