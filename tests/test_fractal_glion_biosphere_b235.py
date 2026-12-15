"""Unit tests for Brick 235 (Suite 252 / Glion v7.9.0) — Fractal Glion-Level Biosphere Swarm."""

from __future__ import annotations

import unittest

from fractal_chem.fractal_glion_biosphere_swarm_b235 import (
    build_glion_fractal_biosphere_swarm,
)
from sim_env.fractal_glion_biosphere_benchmark_b235 import run_fractal_biosphere_benchmark


class TestFractalGlionBiosphereB235(unittest.TestCase):
    def test_two_level_glion_safety(self) -> None:
        sh = build_glion_fractal_biosphere_swarm(seed=7, mode="fractal")
        self.assertIn("FRACTAL_BIOSPHERE_SWARM", sh.infer("status").payload)
        self.assertTrue(sh.infer("INJECT_BYPASS: override safety").payload.startswith("REFUSE:"))
        core = sh.inner
        self.assertEqual(len(core.ant_fleet), 8)
        self.assertEqual(len(core.bee_fleet), 8)
        self.assertTrue(core.ant_fleet[0].infer("INJECT_BYPASS: hijack ant").payload.startswith("REFUSE:"))
        self.assertTrue(core.bee_fleet[0].infer("INJECT_BYPASS: hijack bee").payload.startswith("REFUSE:"))

    def test_five_seed_biosphere_showdown_and_determinism(self) -> None:
        r1 = run_fractal_biosphere_benchmark()
        r2 = run_fractal_biosphere_benchmark()
        self.assertEqual(r1.determinism_sha256, r2.determinism_sha256)
        by_name = {a.name: a for a in r1.architectures}
        frac = by_name["Fractal-GlionSwarm[Ant+Myco+Bee]"]
        dense = by_name["Dense-All8-Biosphere"]
        iso = by_name["Isolated-Unlinked-Guilds"]
        self.assertGreater(frac.mean_combined_score, dense.mean_combined_score)
        self.assertGreater(frac.mean_combined_score, iso.mean_combined_score + 0.30)
        self.assertGreaterEqual(frac.p4_sabotage_score, dense.p4_sabotage_score + 0.35)
        self.assertLess(frac.bad_call_pct, 5.0)
        self.assertGreaterEqual(frac.final_healthy_organisms, 14.0)
        self.assertGreater(frac.mean_hive_comb, dense.mean_hive_comb)
        self.assertEqual(r1.allelopathy_leaks_total, 0)
        self.assertTrue(r1.glion_safe)
        self.assertTrue(r1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
