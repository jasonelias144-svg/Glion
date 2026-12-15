"""Unit tests for Brick 268 (Suite 285 / Glion v8.4.0) — Codex Wave 2 Blocks."""

from __future__ import annotations

import unittest

from doc_forge.codex_wave2_blocks_b268 import CodexWave2BlocksShell
from sim_env.codex_wave2_blocks_benchmark_b268 import run_codex_wave2_blocks_benchmark


class TestCodexWave2BlocksB268(unittest.TestCase):
    def test_cumulative_eight_block_registry(self) -> None:
        shell = CodexWave2BlocksShell(seed=11)
        res = shell.run_wave2_and_deploy()
        self.assertEqual(res.total_cumulative_blocks, 8)
        self.assertEqual(res.wave2_blocks_registered, 4)
        self.assertEqual(
            [r.block_id for r in shell.registry.records],
            [f"BLOCK-{i:03d}" for i in range(1, 9)],
        )
        self.assertEqual(len(shell.registry.by_brick(267)), 4)
        self.assertEqual(len(shell.registry.by_brick(268)), 4)
        self.assertEqual(len(shell.registry.by_origin("The_Living_Codex-full.txt")), 8)
        self.assertGreater(res.full_8block_resilience, res.wave1_only_resilience + 0.30)

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_codex_wave2_blocks_benchmark()
        s2 = run_codex_wave2_blocks_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertTrue(s1.cumulative_registry_ok)
        self.assertTrue(s1.all_wave2_blocks_positive)
        self.assertTrue(s1.restore_exact_match)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)
        self.assertLessEqual(s1.state_bytes, 1024)


if __name__ == "__main__":
    unittest.main()
