"""Unit tests for Brick 131: MultiOperatorHandoffEngine."""

from __future__ import annotations

import unittest

from model_avatar import MultiOperatorHandoffEngine


class TestMultiOperatorHandoffEngine(unittest.TestCase):
    def test_portable_fallback_three_operator_handoff(self) -> None:
        engine = MultiOperatorHandoffEngine()
        try:
            rep = engine.run_multi_operator_handoff_session(
                grok_path="/nonexistent/grok.txt",
                claude_path="/nonexistent/claude.txt",
                multi_agent_path="/nonexistent/ma.txt",
                session_id="test_brick131_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_files)
        self.assertEqual(rep.operators_relayed, 3)
        self.assertEqual(rep.handoff_continuity_score, 1.0)
        self.assertEqual(rep.attribution_diversity_score, 1.0)
        self.assertEqual(rep.socket_frames_verified, 9)
        self.assertTrue(rep.all_hmac_verified)
        self.assertEqual(rep.utility_u_handoff, 1.0)
        self.assertEqual(rep.taxonomy_nodes_before, 25)
        self.assertEqual(rep.taxonomy_nodes_after, 28)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.zoom_all_three_shelves_verified)
        self.assertEqual(rep.handoff_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
