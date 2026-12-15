"""Unit tests for Self-Healing Catch-Up Reflex Synchronization (Brick 32)."""

from __future__ import annotations

import unittest

from sim_env import HttpGlionFederationMesh, HttpGlionPeerNode


class TestHttpPeerCatchupSync(unittest.TestCase):
    """Tests automatic catch-up sync after 503 outage and rejection of untrusted donor ledgers."""

    def test_recovering_peer_closes_missed_level_gap(self) -> None:
        res = HttpGlionFederationMesh.run_live_mesh_scenario(levels=4, seed=51, run_catchup_sync=True)
        sync = res["sync_report"]
        self.assertEqual(sync.reflexes_before, 3)
        self.assertEqual(sync.reflexes_after, 4)
        self.assertEqual(sync.synced_challenges, ["glion_L003_planning"])
        self.assertEqual(res["node3_reflexes"], 4)

    def test_sync_rejects_mismatched_hmac_donor_ledger(self) -> None:
        donor = HttpGlionPeerNode("donor", "math", shared_secret="rogue-key")
        rec = HttpGlionPeerNode("rec", "code", shared_secret="honest-key")
        urls = {donor.peer_id: donor.start(), rec.peer_id: rec.start()}
        try:
            mesh = HttpGlionFederationMesh(urls, shared_secret="honest-key")
            with self.assertRaises(PermissionError):
                mesh.sync_missed_levels("rec", donor_peer_id="donor")
        finally:
            donor.stop()
            rec.stop()


if __name__ == "__main__":
    unittest.main()
