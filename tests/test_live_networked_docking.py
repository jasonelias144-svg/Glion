"""Unit tests for OperatorCoAdaptationMemory and LiveDockingController."""

from __future__ import annotations

import unittest

from model_avatar import LiveDockingController, OperatorCoAdaptationMemory


class TestLiveNetworkedDocking(unittest.TestCase):
    def test_coadaptation_trust_and_blind_spot_memory(self) -> None:
        mem = OperatorCoAdaptationMemory()
        rec0 = mem.get_or_create("op_1", "human", "Pilot")
        base_trust = rec0.trust_score
        base_syn = rec0.synergy_bonus

        mem.record_interaction("op_1", "hazard_rush", "stabilize", vetoed=True, hazard_triggered=False)
        self.assertLess(rec0.trust_score, base_trust)
        self.assertEqual(rec0.blind_spots["hazard_rush"], 1)
        self.assertTrue(len(rec0.proactive_hud_warnings()) == 1)

        mem.record_interaction("op_1", "precision_dock_vector", "precision_dock_vector", vetoed=False, hazard_triggered=False)
        mem.record_interaction("op_1", "precision_dock_vector", "precision_dock_vector", vetoed=False, hazard_triggered=False)
        self.assertGreater(rec0.synergy_bonus, base_syn)
        self.assertEqual(rec0.preferred_actions["precision_dock_vector"], 2)

    def test_submit_intent_without_docking_raises(self) -> None:
        ctrl = LiveDockingController()
        with self.assertRaises(ValueError):
            ctrl.submit_intent("precision_dock_vector")


if __name__ == "__main__":
    unittest.main()
