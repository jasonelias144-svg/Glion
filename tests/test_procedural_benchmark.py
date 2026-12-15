"""Unit tests for ProceduralArenaBenchmark determinism and matched ablation dominance."""

from __future__ import annotations

import unittest

from sim_env.procedural_benchmark import ProceduralArenaBenchmark


class TestProceduralBenchmark(unittest.TestCase):
    def test_seed_generation_is_deterministic(self) -> None:
        c1 = ProceduralArenaBenchmark.generate_challenges(seed=42, count=16)
        c2 = ProceduralArenaBenchmark.generate_challenges(seed=42, count=16)
        self.assertEqual(c1, c2)

    def test_full_complementary_beats_both_ablations(self) -> None:
        results = ProceduralArenaBenchmark.run_suite(seeds=(7, 42), challenges_per_seed=16)
        full, slm_only, no_immune = results[0], results[1], results[2]
        self.assertGreater(full.mean_accuracy, slm_only.mean_accuracy)
        self.assertGreater(full.mean_accuracy, no_immune.mean_accuracy)
        self.assertGreater(full.mean_stability, no_immune.mean_stability)
        table = ProceduralArenaBenchmark.render_markdown_table(results)
        self.assertIn("Full Complementary", table)


if __name__ == "__main__":
    unittest.main()
