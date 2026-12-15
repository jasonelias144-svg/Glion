"""Unit tests for WorldPortalRouter multi-world transitions and transfer gain."""

from __future__ import annotations

import unittest

from model_avatar import DomainSimulationWorld, WorldPortalRouter


class TestWorldPortalRouter(unittest.TestCase):
    def test_portal_preserves_operator_and_engrams(self) -> None:
        w1 = DomainSimulationWorld("w1", "hold", "hazard_a", "strat_a", "m1", "ctrl1")
        w2 = DomainSimulationWorld("w2", "hold", "hazard_b", "strat_b", "m2", "ctrl2")
        router = WorldPortalRouter()
        router.register_world(w1)
        router.register_world(w2)
        router.dock_operator("op_1", "human", "Pilot", mode="copilot_amplified")
        router.step_current_world("strat_a")
        transit = router.portal_to("w2")
        self.assertEqual(transit.from_world_id, "w1")
        self.assertEqual(transit.to_world_id, "w2")
        self.assertEqual(transit.operator_id, "op_1")
        self.assertGreaterEqual(transit.engrams_carried, 1)

    def test_portal_to_unknown_world_raises(self) -> None:
        router = WorldPortalRouter()
        with self.assertRaises(KeyError):
            router.portal_to("nonexistent_world")


if __name__ == "__main__":
    unittest.main()
