"""Unit tests for Brick 294 (Suite 311 / Glion v8.7.0): Zero-Root-Trust Inter-Federation Treaty Mesh."""

from __future__ import annotations

import unittest

from sim_env.inter_federation_treaty_mesh_b294 import (
    WayfarerV870ZeroRootTrustTreatyShell,
)
from sim_env.inter_federation_treaty_mesh_benchmark_b294 import (
    run_zero_root_treaty_mesh_benchmark,
)


class TestZeroRootTreatyMeshB294(unittest.TestCase):
    def test_bilateral_handshakes_mediation_and_attack_defense(self) -> None:
        shell = WayfarerV870ZeroRootTrustTreatyShell(seed=42)
        res = shell.run_zero_root_treaty_mesh_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.peer_federations, 3)
        self.assertEqual(res.events_simulated, 8)
        self.assertEqual(res.events_correct, 8)
        self.assertEqual(res.valid_succeeded, 5)
        self.assertEqual(res.valid_total, 5)
        self.assertEqual(res.invalid_rejected, 3)
        self.assertEqual(res.invalid_total, 3)
        self.assertEqual(res.zero_root_integrity_rate, 1.0)
        self.assertEqual(res.non_escalatory_mediation_rate, 1.0)
        self.assertGreaterEqual(res.governed_stability, 0.88)
        self.assertGreaterEqual(res.stability_lift, 0.65)
        self.assertEqual(res.attacks_blocked, 4)
        self.assertEqual(res.attacks_attempted, 4)
        self.assertTrue(res.mesh_ledger_verified)
        self.assertTrue(all(e.ruling_correct for e in res.events))

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_zero_root_treaty_mesh_benchmark()
        r2 = run_zero_root_treaty_mesh_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.event_accuracy, 1.0)
        self.assertEqual(r1.zero_root_integrity_rate, 1.0)
        self.assertEqual(r1.non_escalatory_mediation_rate, 1.0)
        self.assertEqual(r1.attack_block_rate, 1.0)
        self.assertEqual(r1.mesh_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
