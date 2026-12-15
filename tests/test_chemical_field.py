"""Unit tests for ChemicalField: stability bounds, BIBO limits, Laplacian conservation, and contrast."""

from __future__ import annotations

import unittest

from chem_lang import ChemicalField, CoreLexicon


class TestChemicalField(unittest.TestCase):
    def test_rejects_negative_conductance(self) -> None:
        field = ChemicalField(["a", "b"], CoreLexicon.DEFAULT_TAUS)
        with self.assertRaises(ValueError):
            field.connect("a", "b", -0.1)

    def test_self_connect_is_noop(self) -> None:
        field = ChemicalField(["a"], CoreLexicon.DEFAULT_TAUS)
        field.connect("a", "a", 0.5)
        self.assertEqual(field.max_degree(), 0.0)

    def test_euler_stability_violation_raises(self) -> None:
        field = ChemicalField(["a", "b"], {"DA": 2.0})
        field.connect("a", "b", 0.6)  # 1/2.0 + 0.6 = 1.1 >= 1.0
        self.assertFalse(field.check_euler_stability(dt=1.0))
        with self.assertRaises(ValueError):
            field.step(dt=1.0)

    def test_bibo_upper_bound_and_non_negativity(self) -> None:
        tau = 4.0
        sigma_max = 0.8
        field = ChemicalField(["a", "b"], {"DA": tau})
        field.connect("a", "b", 0.1)
        for _ in range(200):
            field.step(releases={"a": {"DA": sigma_max}, "b": {"DA": 0.0}}, dt=0.5)
            for d in ("a", "b"):
                val = field.get(d, "DA")
                self.assertGreaterEqual(val, 0.0)
                self.assertLessEqual(val, tau * sigma_max + 1e-9)

    def test_laplacian_mass_conservation_at_large_tau(self) -> None:
        # With huge tau (negligible decay) and zero release, symmetric diffusion conserves total mass
        field = ChemicalField(["a", "b", "c"], {"DA": 1e9})
        field.connect("a", "b", 0.2)
        field.connect("b", "c", 0.15)
        field.set_level("a", "DA", 1.2)
        initial_mass = sum(field.get(d, "DA") for d in ("a", "b", "c"))
        for _ in range(50):
            field.step(dt=1.0)
        final_mass = sum(field.get(d, "DA") for d in ("a", "b", "c"))
        self.assertAlmostEqual(initial_mass, final_mass, places=5)
        # All three domains should equalize toward 0.4
        for d in ("a", "b", "c"):
            self.assertAlmostEqual(field.get(d, "DA"), 0.4, places=2)

    def test_signed_contrast_signs_and_zero_baseline_safety(self) -> None:
        field = ChemicalField(["a"], CoreLexicon.DEFAULT_TAUS, epsilon=0.05)
        self.assertEqual(field.signed_contrast("a", "DA"), 0.0)
        field.set_level("a", "DA", 0.5, sync_baseline=True)
        self.assertAlmostEqual(field.signed_contrast("a", "DA"), 0.0)
        field.set_level("a", "DA", 1.0)
        self.assertGreater(field.signed_contrast("a", "DA"), 0.0)
        field.set_level("a", "DA", 0.1)
        self.assertLess(field.signed_contrast("a", "DA"), 0.0)


if __name__ == "__main__":
    unittest.main()
