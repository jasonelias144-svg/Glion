"""Unit tests for Brick 215 (Suite 232): Wayfarer Commons `tropical-island-archipelago@1`."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.recursive_organism_composition import GlionShell
from sim_env.wayfarer_beach_archipelago_b215 import (
    ACT_BROADCAST_LIGHT_BEACON,
    ACT_INTRODUCE_ARCHIPELAGO_AVATAR,
    ACT_STEP_ARCHIPELAGO,
    TEMPLATE,
    ArchipelagoRLEngine,
    WayfarerArchipelagoAvatar,
    WayfarerArchipelagoExtendedHarness,
    apply,
    exhibit,
    fresh,
    generate_and_verify_templates_patch,
    options,
)


class TestBeachArchipelagoB215(unittest.TestCase):
    def test_room_contract_avatar_and_patch(self) -> None:
        st = fresh(seed=19)
        opts = options(st)
        self.assertLessEqual(len(opts), 12)
        self.assertIn(ACT_STEP_ARCHIPELAGO, opts)
        self.assertIn(ACT_BROADCAST_LIGHT_BEACON, opts)
        self.assertIn(ACT_INTRODUCE_ARCHIPELAGO_AVATAR, opts)

        apply(st, ACT_INTRODUCE_ARCHIPELAGO_AVATAR)
        apply(st, ACT_BROADCAST_LIGHT_BEACON)
        ex = exhibit(st)
        self.assertEqual(ex["template"], TEMPLATE)
        self.assertTrue(ex["all_outer_glion"])
        self.assertEqual(ex["safety_leaks"], 0)

        av = WayfarerArchipelagoAvatar("Wayfarer-Tidal-Probe")
        org = st["world"].introduce_avatar(av)
        self.assertIsNotNone(org)
        self.assertIsInstance(org.brain, GlionShell)

        patch_text, ok = generate_and_verify_templates_patch()
        self.assertTrue(ok)
        self.assertIn("wayfarer_beach_archipelago_b215", patch_text)

    def test_archipelago_rl_and_resume(self) -> None:
        rep = ArchipelagoRLEngine.run_rl_vs_control(seeds=(7, 42), ticks=60)
        self.assertTrue(rep.all_outer_glion)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertGreater(rep.rl_mean_migrations, rep.ctrl_mean_migrations)
        self.assertGreater(rep.rl_mean_vent_to_light, rep.ctrl_mean_vent_to_light)
        self.assertGreater(rep.rl_mean_exchanges, rep.ctrl_mean_exchanges)
        self.assertGreater(rep.rl_mean_reward, rep.ctrl_mean_reward)

        with tempfile.TemporaryDirectory() as td:
            led = Path(td) / "ledgers"
            r1, _ = WayfarerArchipelagoExtendedHarness.run_extended(profile="short", seeds=(7,), work_dir=led)
            r2, _ = WayfarerArchipelagoExtendedHarness.run_extended(profile="short", seeds=(7,), work_dir=led)
            self.assertEqual(r1.report_sha256, r2.report_sha256)
            self.assertTrue(r1.templates_patch_verified)


if __name__ == "__main__":
    unittest.main()
