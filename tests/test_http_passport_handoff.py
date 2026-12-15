"""Unit tests for LiveDockingController HTTP passport export and import."""

from __future__ import annotations

import unittest

from model_avatar import LiveDockingController


class TestHttpPassportHandoff(unittest.TestCase):
    def test_controller_export_and_import_passport(self) -> None:
        a = LiveDockingController(world_id="suit_a")
        a.dock("op_1", "human", "Pilot", mode="copilot_amplified")
        a.submit_intent("hazard_burn_blind")
        a.submit_intent("precision_dock_vector")
        passport = a.export_passport("op_1", "suit_a", "mesh_secret")

        b = LiveDockingController(world_id="suit_b")
        res = b.import_passport(passport, "suit_b", "mesh_secret")
        self.assertEqual(res["status"], "imported")
        self.assertEqual(res["affinity"]["blind_spots"], {"hazard_burn_blind": 1})


if __name__ == "__main__":
    unittest.main()
