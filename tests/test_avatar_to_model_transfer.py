"""Unit tests for Brick 129: AvatarToModelTransferEngine."""

from __future__ import annotations

import unittest

from model_avatar import AvatarToModelTransferEngine


class TestAvatarToModelTransferEngine(unittest.TestCase):
    def test_portable_fallback_avatar_to_model_transfer(self) -> None:
        engine = AvatarToModelTransferEngine()
        try:
            rep = engine.run_transfer_experiment(
                doc_path="/nonexistent/canonical_pattern.txt",
                session_id="test_brick129_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertEqual(rep.socket_packets_transferred, 6)
        self.assertTrue(rep.socket_hmac_verified)
        self.assertEqual(rep.bridges_persisted_in_sqlite, 6)
        self.assertTrue(rep.undocked_before_post_eval)
        self.assertGreater(rep.mode2_post_avatar_score, rep.mode2_pre_avatar_score)
        self.assertGreater(rep.autonomous_transfer_uplift_delta, 0.05)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_pattern_verified)
        self.assertEqual(rep.autonomy_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
