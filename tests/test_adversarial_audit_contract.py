"""Unit tests for Brick 139: AdversarialAuditContractEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    AdversarialAuditContractEngine,
    CANONICAL_AUDIT_CONTRACTS,
    LATERAL_AUDIT_BRIDGES,
)


class TestAdversarialAuditContractEngine(unittest.TestCase):
    def test_constants(self) -> None:
        self.assertEqual(len(CANONICAL_AUDIT_CONTRACTS), 5)
        self.assertEqual(len(LATERAL_AUDIT_BRIDGES), 3)

    def test_portable_fallback_adversarial_audit(self) -> None:
        engine = AdversarialAuditContractEngine()
        try:
            rep = engine.run_adversarial_audit_session(
                use_real_file_if_present=False,
                session_id="test_brick139_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertEqual(rep.complementary_h, 0.5)
        self.assertEqual(rep.correlated_h, 0.0)
        self.assertEqual(rep.canary_frozen_true_accepts, 2)
        self.assertEqual(rep.canary_frozen_false_accepts, 0)
        self.assertEqual(rep.canary_naive_false_accepts, 1)
        self.assertEqual(rep.backup_refusal_status, "conflict")
        self.assertEqual(rep.backup_refusal_upward_signals, 1)
        self.assertTrue(rep.naive_backup_downgrade_detected)
        self.assertEqual(rep.wrapper_strict_propagated_failures, 2)
        self.assertEqual(rep.wrapper_naive_overrides, 2)
        self.assertEqual(rep.next_birth_id_after_reopen, "L0_00003")
        self.assertTrue(rep.birth_collision_prevented)
        self.assertTrue(rep.stale_cache_invalidated)
        self.assertTrue(rep.dangling_shortcut_rejected)
        self.assertEqual(rep.contracts_passed, 5)
        self.assertEqual(rep.contracts_total, 5)
        self.assertGreaterEqual(rep.utility_u_audit, 0.99)
        self.assertGreaterEqual(rep.audit_ia_vs_best_baseline, 2.00)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_audit_verified)
        self.assertEqual(rep.audit_integrity_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
