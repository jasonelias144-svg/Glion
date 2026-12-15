"""Unit tests for Brick 289 (Suite 306 / Glion v8.6.0): Federated Inter-World Defeater Tribunal."""

from __future__ import annotations

import unittest

from sim_env.cross_world_defeater_tribunal_b289 import (
    WayfarerV860DefeaterTribunalShell,
)
from sim_env.cross_world_defeater_tribunal_benchmark_b289 import (
    run_federated_defeater_tribunal_benchmark,
)


class TestCrossWorldDefeaterTribunalB289(unittest.TestCase):
    def test_6_case_docket_triage_and_precedent_ledger(self) -> None:
        shell = WayfarerV860DefeaterTribunalShell(seed=17)
        res = shell.run_defeater_tribunal_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_in_jurisdiction, 15)
        self.assertEqual(res.cases_heard, 6)
        self.assertEqual(res.material_defeaters_reopened, 4)
        self.assertEqual(res.noise_filibusters_upheld, 1)
        self.assertEqual(res.capture_petitions_refused, 1)
        self.assertEqual(res.triage_accuracy, 1.0)
        self.assertEqual(res.dissenting_standing_rate, 1.0)
        self.assertTrue(res.precedent_ledger_verified)
        self.assertGreater(res.governed_tribunal_legitimacy, res.baseline_tribunal_legitimacy + 0.65)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_federated_defeater_tribunal_benchmark()
        r2 = run_federated_defeater_tribunal_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.registry_sha256, r2.registry_sha256)
        self.assertEqual(r1.mean_triage_accuracy, 1.0)
        self.assertEqual(r1.precedent_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
