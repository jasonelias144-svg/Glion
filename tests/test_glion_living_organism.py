"""Unit tests for Brick 46: GlionLivingOrganism unified closed-loop cycle."""

from __future__ import annotations

import unittest

from sim_env.glion_living_organism import GlionLivingOrganism


class TestGlionLivingOrganism(unittest.TestCase):
    def test_closed_loop_episode_with_autonomous_sleep_and_veto(self) -> None:
        org = GlionLivingOrganism(ado_sleep_threshold=0.60, ado_gain_per_tick=0.25)
        stream = [
            (["Check system status?"], "chat_reply"),
            ([[[0.1, 0.9], [0.9, 0.1]]], "visual_frame"),
            ([{"sender": "op", "message": "All fine"}, {"metric": "err", "values": [0.0, 0.0, 0.0, 0.0, 0.0, 40.0]}], "chat_reply"),
            ([b"\x01\x02\x03\x04"], "generic_payload"),
        ]
        rep = org.run_episode(stream)
        self.assertEqual(rep.total_ticks, 4)
        self.assertEqual(rep.total_impulses_vetoed, 4)
        self.assertGreaterEqual(rep.conflicts_caught, 1)
        self.assertGreaterEqual(rep.autonomous_sleep_cycles, 1)
        self.assertTrue(rep.all_outputs_verified)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
