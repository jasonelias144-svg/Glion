"""Unit tests for v2.6.0 /taste-transfer Signed Taste Passport demo snapshot."""

from __future__ import annotations

import unittest

from model_avatar import TastePassportTransferEngine


class TestV260TasteTransferControlPlane(unittest.TestCase):
    def test_taste_transfer_snapshot_clean(self) -> None:
        snap = TastePassportTransferEngine.run_demo_snapshot()
        self.assertTrue(snap["same_domain_exact_restore"])
        self.assertTrue(snap["tampered_weights_blocked"])
        self.assertTrue(snap["wiped_veto_blocked"])
        self.assertTrue(snap["wrong_key_blocked"])
        self.assertEqual(snap["domains_transferred"], 2)
        self.assertGreater(snap["mean_kl_reduction_pct"], 75.0)
        self.assertGreater(snap["mean_warm_start_gain"], 1.0)
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
