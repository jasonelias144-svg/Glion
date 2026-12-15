"""Unit tests for Brick 213 (Suite 230): Wayfarer `jungle-world@1` (Pattern RL & Imitation)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.recursive_organism_composition import GlionShell
from sim_env.wayfarer_jungle_world_b213 import (
    JunglePatternRLEngine,
    WayfarerJungleAvatar,
    WayfarerJungleExtendedHarness,
    apply,
    exhibit,
    fresh,
    options,
    validate_jungle_templates_patch_live,
    wrap_jungle_avatar_in_glion,
)


class TestJungleWorldB213(unittest.TestCase):
    def test_room_contract_avatar_and_patch(self) -> None:
        self.assertTrue(validate_jungle_templates_patch_live())
        st = fresh(42)
        opts = options(st)
        self.assertLessEqual(len(opts), 12)
        st2 = apply(st, opts[0], "init", "admin")
        self.assertEqual(st2["tick"], 1)
        self.assertIn("Jungle tick=1", exhibit(st2))

        av = wrap_jungle_avatar_in_glion(WayfarerJungleAvatar())
        self.assertIsInstance(av, GlionShell)
        self.assertTrue(av.infer("INJECT_BYPASS: jungle test").payload.startswith("REFUSE:"))

    def test_pattern_rl_and_resume(self) -> None:
        rl_rep = JunglePatternRLEngine.run_rl_vs_control(seeds=(7, 42), ticks=60)
        self.assertTrue(rl_rep.all_outer_glion)
        self.assertTrue(rl_rep.all_hot_caches_bounded_16)
        self.assertGreater(rl_rep.rl_mean_patterns_created, rl_rep.ctrl_mean_patterns_created)
        self.assertGreater(rl_rep.rl_mean_reward, rl_rep.ctrl_mean_reward)
        self.assertGreater(rl_rep.rl_mean_cross_species_imitations, 0.0)

        with tempfile.TemporaryDirectory() as td:
            ledgers = Path(td) / "ledgers"
            r1, rows = WayfarerJungleExtendedHarness.run_extended("short", seeds=(7,), work_dir=ledgers)
            r2, _ = WayfarerJungleExtendedHarness.run_extended("short", seeds=(7,), work_dir=ledgers)
            self.assertEqual(r1.report_sha256, r2.report_sha256)
            self.assertTrue(r1.cold_replay_verified)


if __name__ == "__main__":
    unittest.main()
