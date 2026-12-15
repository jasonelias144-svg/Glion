"""Unit tests for FederatedOpenWorld (Brick 28)."""

from __future__ import annotations

import unittest

from sim_env import FederatedOpenWorld


class TestFederatedOpenWorld(unittest.TestCase):
    """Tests peer quorum predicate auditing, rogue firewall isolation, and verified reflex distillation."""

    def test_federated_climb_blocks_rogue_and_distills_to_peers(self) -> None:
        rep = FederatedOpenWorld.run_federated_climb(target_levels=8, seed=19)
        self.assertEqual(rep.levels_solved, 8)
        self.assertEqual(rep.final_level_queued, 9)
        self.assertEqual(rep.rogue_proposals_blocked, 2)
        self.assertEqual(rep.poisoned_reflexes_blocked, 2)
        self.assertEqual(rep.peer_reflex_counts["glion_beta"], 8)
        self.assertEqual(rep.peer_reflex_counts["glion_gamma"], 8)
        self.assertLess(rep.peer_trust_scores["glion_rogue"], 0.35)


if __name__ == "__main__":
    unittest.main()
