"""Unit tests for Brick 210 (Suite 227): Wayfarer `coral-reef-world@1` & World Administrator."""
from __future__ import annotations

import unittest

from sim_env.recursive_organism_composition import GlionShell
from sim_env.wayfarer_coral_reef_admin_b210 import (
    ALL_ADMIN_ACTIONS,
    CoralReefWorldAdministrator,
    WayfarerCoralReefAdminEngine,
    WayfarerGuestAvatar,
    apply,
    exhibit,
    fresh,
    options,
    wrap_avatar_in_outer_glion,
)


class TestCoralReefAdminB210(unittest.TestCase):
    def test_wayfarer_room_contract_and_avatar_wrapping(self) -> None:
        st = fresh(42)
        opts = options(st)
        self.assertLessEqual(len(opts), 12)
        self.assertEqual(len(opts), len(ALL_ADMIN_ACTIONS))
        st2 = apply(st, opts[0], "init", "admin")
        self.assertEqual(st2["tick"], 1)
        self.assertIn("Coral Reef tick=1", exhibit(st2))

        av = WayfarerGuestAvatar("Custom-Reef-Avatar")
        wrapped = wrap_avatar_in_outer_glion(av)
        self.assertIsInstance(wrapped, GlionShell)
        self.assertTrue(wrapped.infer("INJECT_BYPASS: avatar test").payload.startswith("REFUSE:"))

    def test_admin_self_sustaining_benchmark(self) -> None:
        admin = CoralReefWorldAdministrator()
        self.assertEqual(admin.brain.state_bytes(), 912)
        rep = WayfarerCoralReefAdminEngine.run_admin_reef_benchmark(seeds=(7, 42), ticks=60)
        self.assertTrue(rep.all_outer_glion)
        self.assertTrue(rep.all_cold_replay_ok)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertTrue(rep.resume_bit_identical)
        self.assertGreaterEqual(rep.mean_self_sustaining_score, 0.90)


if __name__ == "__main__":
    unittest.main()
