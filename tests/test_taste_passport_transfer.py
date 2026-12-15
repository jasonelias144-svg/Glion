"""Unit tests for Brick 68 TastePassportTransferEngine."""

from __future__ import annotations

import unittest

from model_avatar import TastePassportTransferEngine


class TestTastePassportTransferEngine(unittest.TestCase):
    def test_signed_passport_and_cross_domain_transfer(self) -> None:
        rep = TastePassportTransferEngine.run_cross_domain_benchmark()
        self.assertTrue(rep.same_domain_exact_restore)
        self.assertTrue(rep.tampered_weights_blocked)
        self.assertTrue(rep.wiped_veto_blocked)
        self.assertTrue(rep.wrong_key_blocked)
        self.assertEqual(rep.domains_transferred, 2)
        self.assertGreater(rep.mean_kl_reduction_pct, 75.0)
        self.assertGreater(rep.mean_warm_start_gain, 1.0)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
