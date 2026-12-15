"""Unit tests for Brick 267 (Suite 284 / Glion v8.4.0) — Codex Blocks Guild."""

from __future__ import annotations

import unittest

from doc_forge.codex_blocks_guild_b267 import CodexBlocksGuildShell
from sim_env.codex_blocks_guild_benchmark_b267 import run_codex_blocks_guild_benchmark


class TestCodexBlocksGuildB267(unittest.TestCase):
    def test_block_registry_numbering_and_origin_tracking(self) -> None:
        shell = CodexBlocksGuildShell(seed=11)
        res = shell.run_guild_and_deploy()
        self.assertEqual(res.blocks_registered, 4)
        self.assertEqual(res.distinct_authors, 4)
        self.assertEqual(res.repairs_recovered, 2)
        self.assertEqual(res.saboteurs_blocked, 2)
        ids = [r.block_id for r in shell.registry.records]
        self.assertEqual(ids, ["BLOCK-001", "BLOCK-002", "BLOCK-003", "BLOCK-004"])
        for r in shell.registry.records:
            self.assertEqual(r.origin_document, "The_Living_Codex-full.txt")
            self.assertEqual(r.built_in_brick, 267)
            self.assertGreater(r.live_lift, 0.0)
        summary = shell.registry.format_evaluation_summary()
        self.assertIn("BLOCK-001", summary)
        self.assertIn("BLOCK-004", summary)

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_codex_blocks_guild_benchmark()
        s2 = run_codex_blocks_guild_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertTrue(s1.registry_provenance_ok)
        self.assertTrue(s1.all_four_blocks_positive_lift)
        self.assertTrue(s1.restore_exact_match)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)
        self.assertLessEqual(s1.state_bytes, 1024)


if __name__ == "__main__":
    unittest.main()
