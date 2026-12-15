"""Unit tests for Brick 81 OrganismCheckpointVault (signed cross-week continuity)."""

from __future__ import annotations

import unittest

from model_avatar import OrganismCheckpointVault


class TestOrganismCheckpointVault(unittest.TestCase):
    def test_signed_checkpoint_and_week2_continuity(self) -> None:
        rep = OrganismCheckpointVault.run_continuity_benchmark()
        self.assertTrue(rep.engram_merkle_root_match)
        self.assertTrue(rep.tampered_mastery_blocked)
        self.assertTrue(rep.erased_engram_blocked)
        self.assertTrue(rep.wrong_key_blocked)
        self.assertEqual(rep.restored_engrams_count, rep.week1_engrams_sealed)
        self.assertGreater(rep.continuity_ia_ratio, 1.3)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
