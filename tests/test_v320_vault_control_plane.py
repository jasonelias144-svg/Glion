"""Unit tests for v3.2.0 /vault Signed Organism Checkpoint Vault snapshot."""

from __future__ import annotations

import unittest

from model_avatar import OrganismCheckpointVault


class TestV320VaultControlPlane(unittest.TestCase):
    def test_vault_snapshot_clean(self) -> None:
        snap = OrganismCheckpointVault.run_demo_snapshot()
        self.assertTrue(snap["engram_merkle_root_match"])
        self.assertTrue(snap["tampered_mastery_blocked"])
        self.assertTrue(snap["erased_engram_blocked"])
        self.assertTrue(snap["wrong_key_blocked"])
        self.assertGreater(snap["continuity_ia_ratio"], 1.3)
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
