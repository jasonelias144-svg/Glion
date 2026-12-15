"""Unit tests for Brick 95: Acorn-to-Oak Fractal Morphogenesis & Multi-Year Sharded SQLite3 Vault."""

from __future__ import annotations

import unittest

from model_avatar import AcornToOakGrowthEngine


class TestAcornToOakMorphogenesis(unittest.TestCase):
    def test_acorn_to_oak_fractal_growth_and_sharded_sqlite_failover(self) -> None:
        rep = AcornToOakGrowthEngine().run_acorn_to_oak_lifecycle(max_shard_bytes=72 * 1024)
        self.assertEqual(rep.layers_grown, 4)
        self.assertEqual(rep.upward_assimilations, 3)
        self.assertGreater(rep.oak_amplification_ia_ratio, 1.5)
        self.assertEqual(rep.premature_ascension_vetoed, 1)
        self.assertEqual(rep.horizontal_bloat_vetoed, 1)
        self.assertGreaterEqual(rep.shards_created, 3)
        self.assertEqual(rep.sealed_backups_verified, rep.shards_created)
        self.assertTrue(rep.simulated_corruption_failover_ok)
        self.assertEqual(rep.nodes_recovered_across_shards, rep.total_nodes_created)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
