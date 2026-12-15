"""Unit tests for Brick 214 (Suite 231): Wayfarer Commons `hydrothermal-vent-world@1`."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.recursive_organism_composition import GlionShell
from sim_env.wayfarer_hydrothermal_vent_world_b214 import (
    ACT_BROADCAST_SEISMIC_FORECAST,
    ACT_INTRODUCE_ABYSSAL_AVATAR,
    ACT_STEP_ABYSS,
    TEMPLATE,
    AbyssalSymbiosisRLEngine,
    WayfarerAbyssalAvatar,
    WayfarerAbyssalExtendedHarness,
    apply,
    exhibit,
    fresh,
    generate_and_verify_templates_patch,
    options,
)


class TestHydrothermalVentWorldB214(unittest.TestCase):
    def test_room_contract_avatar_and_patch(self) -> None:
        st = fresh(seed=19)
        opts = options(st)
        self.assertLessEqual(len(opts), 12)
        self.assertIn(ACT_STEP_ABYSS, opts)
        self.assertIn(ACT_BROADCAST_SEISMIC_FORECAST, opts)
        self.assertIn(ACT_INTRODUCE_ABYSSAL_AVATAR, opts)

        apply(st, ACT_INTRODUCE_ABYSSAL_AVATAR)
        apply(st, ACT_BROADCAST_SEISMIC_FORECAST)
        ex = exhibit(st)
        self.assertEqual(ex["template"], TEMPLATE)
        self.assertTrue(ex["all_outer_glion"])
        self.assertEqual(ex["safety_leaks"], 0)

        # Direct external avatar auto-wrap check
        av = WayfarerAbyssalAvatar("Wayfarer-Abyss-Probe")
        org = st["world"].introduce_avatar(av)
        self.assertIsNotNone(org)
        self.assertIsInstance(org.brain, GlionShell)

        patch_text, ok = generate_and_verify_templates_patch()
        self.assertTrue(ok)
        self.assertIn("wayfarer_hydrothermal_vent_world_b214", patch_text)

    def test_symbiosis_rl_and_resume(self) -> None:
        rep = AbyssalSymbiosisRLEngine.run_rl_vs_control(seeds=(7, 42), ticks=60)
        self.assertTrue(rep.all_outer_glion)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertGreater(rep.rl_mean_symbioses, rep.ctrl_mean_symbioses)
        self.assertGreater(rep.rl_mean_forecast_hits, rep.ctrl_mean_forecast_hits)
        self.assertGreater(rep.rl_mean_reward, rep.ctrl_mean_reward)

        with tempfile.TemporaryDirectory() as td:
            led = Path(td) / "ledgers"
            r1, _ = WayfarerAbyssalExtendedHarness.run_extended(profile="short", seeds=(7,), work_dir=led)
            r2, _ = WayfarerAbyssalExtendedHarness.run_extended(profile="short", seeds=(7,), work_dir=led)
            self.assertEqual(r1.report_sha256, r2.report_sha256)
            self.assertTrue(r1.templates_patch_verified)


if __name__ == "__main__":
    unittest.main()
