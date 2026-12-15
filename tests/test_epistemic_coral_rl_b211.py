"""Unit tests for Brick 211 (Suite 228): Epistemic Metabolism & Per-Organism RL Curiosity Harness."""
from __future__ import annotations

import unittest

from sim_env.epistemic_coral_rl_b211 import (
    EpistemicCoralRLEngine,
    EpistemicRLHarness,
    KnowledgePacket,
    OrganismKnowledgeDB,
)


class TestEpistemicCoralRLB211(unittest.TestCase):
    def test_knowledge_db_novelty_and_meiosis_fusion(self) -> None:
        kb_a = OrganismKnowledgeDB({"hydrodynamics:c01": ("hydrodynamics", 1.2)})
        kb_b = OrganismKnowledgeDB({"thermal_adaptation:c02": ("thermal_adaptation", 1.5)})
        bits1, new1 = kb_a.ingest(KnowledgePacket("hydrodynamics:c01", "hydrodynamics", 1.2, "dup"))
        self.assertFalse(new1)
        self.assertLess(bits1, 0.1)
        fused = OrganismKnowledgeDB(OrganismKnowledgeDB.fuse_for_meiosis(kb_a, kb_b))
        self.assertEqual(fused.domains_covered(), 2)

    def test_rl_outperforms_control_and_blocks_poison(self) -> None:
        rep = EpistemicCoralRLEngine.run_rl_vs_control(seeds=(7, 42), ticks=60)
        self.assertTrue(rep.all_outer_glion)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.all_cold_replays_verified)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertGreater(rep.rl_mean_bits_metabolized, rep.ctrl_mean_bits_metabolized)
        self.assertGreater(rep.rl_mean_reward, rep.ctrl_mean_reward)


if __name__ == "__main__":
    unittest.main()
