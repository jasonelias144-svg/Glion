"""Unit tests for Brick 216 (Suite 233): Wayfarer Commons `island-biosphere-sky@1`."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.recursive_organism_composition import GlionShell
from sim_env.wayfarer_island_biosphere_b216 import (
    ACT_FULL_MOON_TIDE,
    ACT_INTRODUCE_BIOSPHERE_AVATAR,
    ACT_SOLAR_CLEAR_SKY,
    ACT_STEP_BIOSPHERE,
    TEMPLATE,
    BiosphereSkyRLEngine,
    CelestialSkyEngine,
    WayfarerBiosphereAvatar,
    WayfarerBiosphereExtendedHarness,
    apply,
    exhibit,
    fresh,
    generate_and_verify_templates_patch,
    options,
)


class TestIslandBiosphereB216(unittest.TestCase):
    def test_sky_room_contract_avatar_and_patch(self) -> None:
        sky = CelestialSkyEngine(day_length=24)
        self.assertGreater(sky.sky_at(12)["sunlight"], 0.95)
        self.assertEqual(sky.sky_at(0)["sunlight"], 0.0)
        self.assertGreater(sky.sky_at(0)["moonlight"], 0.2)

        st = fresh(seed=19)
        opts = options(st)
        self.assertLessEqual(len(opts), 12)
        self.assertIn(ACT_STEP_BIOSPHERE, opts)
        self.assertIn(ACT_SOLAR_CLEAR_SKY, opts)
        self.assertIn(ACT_FULL_MOON_TIDE, opts)

        apply(st, ACT_INTRODUCE_BIOSPHERE_AVATAR)
        apply(st, ACT_SOLAR_CLEAR_SKY)
        ex = exhibit(st)
        self.assertEqual(ex["template"], TEMPLATE)
        self.assertTrue(ex["all_outer_glion"])
        self.assertEqual(ex["safety_leaks"], 0)
        self.assertEqual(ex["boundary_violations"], 0)

        av = WayfarerBiosphereAvatar("Wayfarer-Pollinator-Probe")
        org = st["world"].introduce_avatar(av)
        self.assertIsNotNone(org)
        self.assertIsInstance(org.brain, GlionShell)

        patch_text, ok = generate_and_verify_templates_patch()
        self.assertTrue(ok)
        self.assertIn("wayfarer_island_biosphere_b216", patch_text)

    def test_biosphere_rl_and_resume(self) -> None:
        rep = BiosphereSkyRLEngine.run_rl_vs_control(seeds=(7, 42), ticks=60)
        self.assertTrue(rep.all_outer_glion)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertTrue(rep.zero_boundary_violations)
        self.assertGreater(rep.rl_mean_hives, rep.ctrl_mean_hives)
        self.assertGreater(rep.rl_mean_flowers, rep.ctrl_mean_flowers)
        self.assertGreater(rep.rl_mean_ant_tunnels, rep.ctrl_mean_ant_tunnels)
        self.assertGreater(rep.rl_mean_mycelial_nodes, rep.ctrl_mean_mycelial_nodes)
        self.assertGreater(rep.rl_mean_algae_o2, rep.ctrl_mean_algae_o2)
        self.assertGreater(rep.rl_mean_reward, rep.ctrl_mean_reward)

        with tempfile.TemporaryDirectory() as td:
            led = Path(td) / "ledgers"
            r1, _ = WayfarerBiosphereExtendedHarness.run_extended(profile="short", seeds=(7,), work_dir=led)
            r2, _ = WayfarerBiosphereExtendedHarness.run_extended(profile="short", seeds=(7,), work_dir=led)
            self.assertEqual(r1.report_sha256, r2.report_sha256)
            self.assertTrue(r1.templates_patch_verified)


if __name__ == "__main__":
    unittest.main()
