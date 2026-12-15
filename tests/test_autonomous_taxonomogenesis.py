"""Unit tests for Brick 111: AutonomousTaxonomogenesisEngine."""

from __future__ import annotations

import unittest

from model_avatar import AutonomousTaxonomogenesisEngine


class TestAutonomousTaxonomogenesis(unittest.TestCase):
    def test_falsification_gated_sqlite_taxonomy_expansion(self) -> None:
        rep = AutonomousTaxonomogenesisEngine().run_taxonomogenesis_cycle()
        self.assertEqual(rep.final_taxonomy_nodes, 28)
        self.assertEqual(rep.disciplines_minted, 3)
        self.assertEqual(rep.traps_rejected, 2)
        self.assertEqual(rep.false_shelf_pollution_count, 0)
        self.assertGreaterEqual(rep.taxonomogenesis_ia_ratio, 3.50)
        self.assertEqual(rep.minted_zoom_retrievals_verified, 3)
        self.assertTrue(rep.sqlite_reopen_verified)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
