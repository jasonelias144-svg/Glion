"""Unit tests for AffinityPassportStore HMAC-SHA256 verification and cross-suit trust damping."""

from __future__ import annotations

import copy
import unittest

from model_avatar import AffinityPassportStore, OperatorCoAdaptationMemory


class TestAffinityPassportStore(unittest.TestCase):
    def test_sign_verify_and_cross_suit_damping(self) -> None:
        mem_a = OperatorCoAdaptationMemory()
        mem_a.get_or_create("op_pilot", "human", "Pilot")
        mem_a.record_interaction("op_pilot", "hazard_x", "stabilize", vetoed=True, hazard_triggered=False)
        for _ in range(3):
            mem_a.record_interaction("op_pilot", "precision_dock_vector", "precision_dock_vector", vetoed=False, hazard_triggered=False)

        passport = AffinityPassportStore.export_passport(mem_a, "op_pilot", "suit_a", "secret_key")
        self.assertTrue(AffinityPassportStore.verify_passport(passport, "secret_key"))
        self.assertFalse(AffinityPassportStore.verify_passport(passport, "other_key"))

        mem_b = OperatorCoAdaptationMemory()
        rec_b = AffinityPassportStore.import_passport(passport, mem_b, "suit_b", "secret_key", cross_suit_damping=0.80)
        self.assertEqual(rec_b.blind_spots, {"hazard_x": 1})
        self.assertGreater(rec_b.synergy_bonus, mem_b.base_synergy)

        tampered = copy.deepcopy(passport)
        tampered["payload"]["affinity"]["safe_steps"] = 999
        with self.assertRaises(ValueError):
            AffinityPassportStore.import_passport(tampered, OperatorCoAdaptationMemory(), "suit_b", "secret_key")


if __name__ == "__main__":
    unittest.main()
