"""Unit tests for Brick 336 (Suite 353 / Glion v9.4.0) BLOCK-098 (P2) live deployment."""

from __future__ import annotations

import unittest

from sim_env.architects_block098_kaggle48h_polyrhythm_b336 import (
    WayfarerV940ArchitectsBlock098Shell,
)
from sim_env.architects_block098_kaggle48h_polyrhythm_benchmark_b336 import (
    DEFAULT_SEEDS,
    run_architects_block098_benchmark,
)


class TestArchitectsBlock098Kaggle48hPolyrhythmB336(unittest.TestCase):
    def test_single_seed_block098_wal_and_polyrhythm(self) -> None:
        shell = WayfarerV940ArchitectsBlock098Shell(seed=42)
        res = shell.run_architects_block098_cycle()
        self.assertTrue(res.charter_verified)
        self.assertTrue(res.kaggle_runner_verified)
        self.assertTrue(res.wal_sqlite_resume_exact)
        self.assertEqual(res.base_blocks, 97)
        self.assertEqual(res.active_blocks_after_deploy, 98)
        self.assertEqual(res.p_blocks_live, 2)
        self.assertEqual(res.bins_simulated, 576)
        self.assertEqual(res.checkpoints_written, 48)
        self.assertEqual(res.crash_resume_drift, 0.0)
        self.assertEqual(res.tempo_hijack_or_checkpoint_breaches, 0)
        self.assertGreaterEqual(res.min_polyrhythm_coherence, 0.96)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_five_seed_determinism_and_glion_shell_invariants(self) -> None:
        s1 = run_architects_block098_benchmark(seeds=DEFAULT_SEEDS)
        s2 = run_architects_block098_benchmark(seeds=DEFAULT_SEEDS)
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_bins_simulated, 2880)
        self.assertEqual(s1.total_checkpoints_written, 240)
        self.assertEqual(s1.total_breaches, 0)
        self.assertTrue(s1.hot_cache_ok)
        self.assertTrue(s1.state_bytes_ok)
        self.assertTrue(s1.restore_exact)
        self.assertEqual(s1.safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
