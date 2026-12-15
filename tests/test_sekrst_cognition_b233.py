"""Unit tests for Brick 233 (Suite 250 / Glion v7.9.0) — Šekrst Minimal-Cognition Substrate."""

from __future__ import annotations

import unittest

from fractal_chem.sekrst_minimal_cognition_b233 import (
    SekrstMycoCognitionColony,
    StdlibNutrientField,
    angle_diff,
    build_glion_mycocognition2,
)
from sim_env.sekrst_cognition_benchmark_b233 import run_sekrst_cognition_benchmark


class TestSekrstCognitionB233(unittest.TestCase):
    def test_angle_diff_wrapping(self) -> None:
        self.assertAlmostEqual(angle_diff(3.1, -3.1), -(2.0 * 3.141592653589793 - 6.2), places=5)
        self.assertAlmostEqual(angle_diff(0.2, 0.2), 0.0, places=9)

    def test_stdlib_field_sample_and_consume(self) -> None:
        f = StdlibNutrientField(40, 40, initial=0.0)
        f.add_gaussian(20.0, 20.0, amplitude=1.0, sigma=5.0)
        peak = f.sample(20.0, 20.0)
        self.assertAlmostEqual(peak, 1.0, places=5)
        taken = f.consume(20.0, 20.0, 0.25)
        self.assertAlmostEqual(taken, 0.25, places=5)
        self.assertLess(f.sample(20.0, 20.0), peak)

    def test_glion_shell_adapter_interface(self) -> None:
        shell = build_glion_mycocognition2(seed=7)
        self.assertEqual(shell.canonical_name, "Glion[MycoCognition-2]")
        self.assertLessEqual(shell.state_bytes(), 768)
        out = shell.infer("forage nutrient gradient")
        self.assertIn("MYCOCOGNITION2", out.payload)

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_sekrst_cognition_benchmark()
        s2 = run_sekrst_cognition_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertGreater(s1.primed_slowdown_energy, s1.fresh_slowdown_energy + 0.10)
        self.assertGreater(s1.blend_efficiency, s1.additive_efficiency)
        self.assertGreater(s1.blend_efficiency, s1.off_efficiency)
        self.assertLess(s1.blend_jitter, s1.additive_jitter)
        self.assertGreater(s1.active_recovery_ratio, s1.frozen_recovery_ratio + 0.15)
        self.assertGreater(s1.persistent_harvest, s1.reset_harvest)
        self.assertGreater(s1.persistent_dmg_harvest, s1.reset_dmg_harvest)
        self.assertGreater(s1.peak_alpha, 0.0)
        self.assertGreater(s1.mean_pruned, 0.0)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
