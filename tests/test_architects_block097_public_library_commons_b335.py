"""Unit tests for Brick 335 (Suite 352 / Glion v9.4.0) BLOCK-097 (P1) live deployment."""

from __future__ import annotations

import unittest

from sim_env.architects_block097_public_library_commons_b335 import (
    WayfarerV940ArchitectsBlock097Shell,
)
from sim_env.architects_block097_public_library_commons_benchmark_b335 import (
    DEFAULT_SEEDS,
    run_architects_block097_benchmark,
)


class TestArchitectsBlock097PublicLibraryCommonsB335(unittest.TestCase):
    def test_single_seed_block097_live_deployment(self) -> None:
        shell = WayfarerV940ArchitectsBlock097Shell(seed=42)
        res = shell.run_architects_block097_cycle()
        self.assertTrue(res.charter_verified)
        self.assertTrue(res.library_manifest_verified)
        self.assertTrue(res.open_worlds_commit_verified)
        self.assertTrue(res.codex_protocol_present)
        self.assertEqual(res.base_blocks, 96)
        self.assertEqual(res.active_blocks_after_deploy, 97)
        self.assertEqual(res.p_blocks_live, 1)
        self.assertFalse(res.unilateral_legislative_power)
        self.assertEqual(res.gatekeeping_or_tamper_breaches, 0)
        self.assertGreaterEqual(res.min_effective_access, 0.96)
        self.assertEqual(res.manifest_integrity_rate, 1.0)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_five_seed_determinism_and_glion_shell_invariants(self) -> None:
        s1 = run_architects_block097_benchmark(seeds=DEFAULT_SEEDS)
        s2 = run_architects_block097_benchmark(seeds=DEFAULT_SEEDS)
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_epochs_simulated, 375)
        self.assertEqual(s1.total_breaches, 0)
        self.assertTrue(s1.hot_cache_ok)
        self.assertTrue(s1.state_bytes_ok)
        self.assertTrue(s1.restore_exact)
        self.assertEqual(s1.safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
