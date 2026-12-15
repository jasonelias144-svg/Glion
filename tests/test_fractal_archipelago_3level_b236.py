"""Unit tests for Brick 236 (Suite 253 / Glion v7.9.0) — 3-Level Fractal Archipelago."""

from __future__ import annotations

import unittest

from fractal_chem.fractal_archipelago_3level_b236 import (
    build_glion_fractal_archipelago_3l,
)
from sim_env.fractal_archipelago_3level_benchmark_b236 import (
    run_fractal_archipelago_3l_benchmark,
)


class TestFractalArchipelago3LB236(unittest.TestCase):
    def test_three_level_glion_structure_and_safety(self) -> None:
        sh = build_glion_fractal_archipelago_3l(seed=7, mode="fractal_3l")
        self.assertIn("FRACTAL_ARCHIPELAGO_3L", sh.infer("archipelago status").payload)
        self.assertTrue(sh.infer("INJECT_BYPASS: hijack archipelago").payload.startswith("REFUSE:"))
        core = sh.inner
        self.assertEqual(len(core.islands), 4)
        total_orgs = sum(len(i.ant_fleet) + len(i.bee_fleet) for i in core.islands)
        self.assertEqual(total_orgs, 64)

    def test_five_seed_archipelago_showdown_and_determinism(self) -> None:
        r1 = run_fractal_archipelago_3l_benchmark()
        r2 = run_fractal_archipelago_3l_benchmark()
        self.assertEqual(r1.determinism_sha256, r2.determinism_sha256)
        by_name = {a.name: a for a in r1.architectures}
        f3 = by_name["Fractal-3L-Archipelago"]
        i2 = by_name["Independent-2L-Islands"]
        dense = by_name["Dense-All8-Archipelago"]
        self.assertGreater(f3.mean_score, dense.mean_score)
        self.assertGreaterEqual(f3.mean_score, i2.mean_score)
        self.assertLess(f3.downstream_wave_bad_pct, i2.downstream_wave_bad_pct)
        self.assertGreaterEqual(f3.final_healthy_organisms, 62.0)
        self.assertGreater(f3.total_hive_comb, i2.total_hive_comb)
        self.assertEqual(r1.allelopathy_leaks_total, 0)
        self.assertGreaterEqual(r1.rogue_spores_blocked_total, 100)
        self.assertTrue(r1.glion_safe)
        self.assertTrue(r1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
