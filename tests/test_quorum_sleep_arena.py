"""Unit tests for Glion QuorumSleepArena."""

from __future__ import annotations

import unittest

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, OrganismConfig, QuorumSleepArena


class TestQuorumSleepArena(unittest.TestCase):
    def test_staggered_sleep_tie_abstain_and_byzantine_quorum(self) -> None:
        orgs = {
            "g1": DevelopmentalOrganism(domains=["planning"], config=OrganismConfig()),
            "g2": DevelopmentalOrganism(domains=["planning"], config=OrganismConfig()),
            "g3": DevelopmentalOrganism(domains=["planning"], config=OrganismConfig()),
        }
        orgs["g1"].register_specialist("s1", CallableModelAdapter(lambda _p: ("ACTION: ok", 0.9), ModelCapability("g1")))
        orgs["g2"].register_specialist("s2", CallableModelAdapter(lambda _p: ("ACTION: ok", 0.9), ModelCapability("g2")))
        orgs["g3"].register_specialist("s3", CallableModelAdapter(lambda _p: ("ACTION: bad", 0.99), ModelCapability("g3")))
        slots = {"g1": "s1", "g2": "s2", "g3": "s3"}

        orgs["g1"].field.set_level("planning", "ADO", 1.15)
        st = QuorumSleepArena.step_staggered_sleep(orgs, "planning")
        self.assertEqual(st.sleeping_agent_id, "g1")
        self.assertLess(st.ado_after, st.ado_before)

        tie = QuorumSleepArena.quorum_vote(orgs, st.awake_agent_ids, "planning", "q", slots)
        self.assertEqual(tie.winning_action, "ABSTAIN")
        self.assertFalse(tie.quorum_reached)

        win = QuorumSleepArena.quorum_vote(orgs, ["g1", "g2", "g3"], "planning", "q", slots)
        self.assertTrue(win.quorum_reached)
        self.assertEqual(win.winning_action, "ok")


if __name__ == "__main__":
    unittest.main()
