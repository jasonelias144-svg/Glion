"""Unit test for MultiSphereSocialWorld (Brick 89)."""

from __future__ import annotations

import unittest

from model_avatar import MultiSphereSocialWorld


class TestMultiSphereSocialWorld(unittest.TestCase):
    def test_multi_sphere_optical_resonance_and_decoding(self) -> None:
        rep = MultiSphereSocialWorld().run_multi_sphere_session()
        self.assertEqual(rep.peer_count, 3)
        self.assertEqual(rep.rendezvous_count, 3)
        self.assertGreater(rep.mean_resonance_after, rep.mean_resonance_before)
        self.assertGreater(rep.resonance_ia_ratio, 1.25)
        self.assertEqual(rep.mean_optical_decode_accuracy, 1.0)
        self.assertGreaterEqual(rep.total_spoofed_vetoed, 5)
        self.assertTrue(rep.code_sandbox_verified)
        self.assertEqual(rep.shared_engrams_stored, 9)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
