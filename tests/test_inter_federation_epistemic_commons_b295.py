"""Unit tests for Brick 295 (Suite 312 / Glion v8.7.0): Cross-Federation Epistemic Commons Exchange."""

from __future__ import annotations

import unittest

from sim_env.inter_federation_epistemic_commons_b295 import (
    WayfarerV870EpistemicCommonsShell,
)
from sim_env.inter_federation_epistemic_commons_benchmark_b295 import (
    run_epistemic_commons_benchmark,
)


class TestEpistemicCommonsB295(unittest.TestCase):
    def test_epistemic_triage_defeaters_and_poison_defense(self) -> None:
        shell = WayfarerV870EpistemicCommonsShell(seed=42)
        res = shell.run_epistemic_commons_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.peer_federations, 3)
        self.assertEqual(res.submissions_simulated, 8)
        self.assertEqual(res.submissions_correct, 8)
        self.assertEqual(res.valid_processed, 5)
        self.assertEqual(res.valid_total, 5)
        self.assertEqual(res.poisoned_quarantined, 3)
        self.assertEqual(res.poisoned_total, 3)
        self.assertEqual(res.defeater_reopen_rate, 1.0)
        self.assertEqual(res.pluralism_preserved_rate, 1.0)
        self.assertGreaterEqual(res.governed_epistemic_integrity, 0.88)
        self.assertGreaterEqual(res.epistemic_lift, 0.65)
        self.assertEqual(res.poisons_blocked, 4)
        self.assertEqual(res.poisons_attempted, 4)
        self.assertTrue(res.epistemic_ledger_verified)
        self.assertTrue(all(s.ruling_correct for s in res.submissions))

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_epistemic_commons_benchmark()
        r2 = run_epistemic_commons_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.triage_accuracy, 1.0)
        self.assertEqual(r1.defeater_reopen_rate, 1.0)
        self.assertEqual(r1.pluralism_preserved_rate, 1.0)
        self.assertEqual(r1.poison_block_rate, 1.0)
        self.assertEqual(r1.epistemic_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
