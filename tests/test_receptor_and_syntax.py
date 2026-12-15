"""Unit tests for Receptor kinetics, allostery, desensitization equilibrium, ModulationAlgebra, and CoincidenceGate."""

from __future__ import annotations

import unittest

from chem_lang import CoincidenceGate, ModulationAlgebra, Receptor


class TestReceptorAndSyntax(unittest.TestCase):
    def test_hill_half_activation_and_bounds(self) -> None:
        rec = Receptor("D1", "DA", kd_base=0.85, hill_n=4.0)
        self.assertEqual(rec.raw_occupancy(0.0), 0.0)
        self.assertEqual(rec.raw_occupancy(-1.0), 0.0)
        self.assertAlmostEqual(rec.raw_occupancy(0.85), 0.5, places=12)
        self.assertLess(rec.raw_occupancy(0.40), rec.raw_occupancy(0.85))
        self.assertLess(rec.raw_occupancy(0.85), rec.raw_occupancy(1.50))

    def test_allosteric_pam_and_singularity_free_nam(self) -> None:
        rec = Receptor("R", "DA", kd_base=0.80, hill_n=3.0, allosteric_modulators={"PAM": 2.0, "NAM": -10.0})
        kd_pam = rec.effective_kd(co_concentrations={"PAM": 1.0})
        self.assertAlmostEqual(kd_pam, 0.80 / 3.0, places=12)
        # Strong NAM must raise Kd smoothly without division-by-zero or negative Kd
        kd_nam = rec.effective_kd(co_concentrations={"NAM": 5.0})
        self.assertAlmostEqual(kd_nam, 0.80 * (1.0 + 50.0), places=12)
        self.assertGreater(kd_nam, 0.80)

    def test_desensitization_converges_to_exact_steady_state(self) -> None:
        rec = Receptor("a1", "NE", kd_base=0.85, hill_n=4.0, k_rec=0.20, k_des=0.60)
        c_flood = 1.20
        rho = rec.raw_occupancy(c_flood)
        expected_r_star = rec.k_rec / (rec.k_rec + rec.k_des * rho)
        for _ in range(120):
            rec.step(c_flood, dt=0.5)
            self.assertGreaterEqual(rec.surface_fraction, 0.0)
            self.assertLessEqual(rec.surface_fraction, 1.0)
        self.assertAlmostEqual(rec.surface_fraction, expected_r_star, places=4)

    def test_exact_commutator_identity_across_grid(self) -> None:
        for g in (0.5, 1.0, 1.75, 3.0):
            for theta in (0.0, 0.25, 0.60):
                s = max(theta, theta / g) + 0.5
                gap = ModulationAlgebra.commutator(s, g, theta)
                self.assertAlmostEqual(gap, theta * (1.0 - g), places=12)

    def test_shunting_monotonicity(self) -> None:
        s0 = ModulationAlgebra.lateral_suppress(1.0, [], lam=0.8)
        s1 = ModulationAlgebra.lateral_suppress(1.0, [0.5], lam=0.8)
        s2 = ModulationAlgebra.lateral_suppress(1.0, [0.5, 1.0], lam=0.8)
        self.assertEqual(s0, 1.0)
        self.assertGreater(s0, s1)
        self.assertGreater(s1, s2)
        self.assertGreater(s2, 0.0)

    def test_coincidence_gate_blocks_idle_and_flips_on_negative_contrast(self) -> None:
        gate = CoincidenceGate(tau_e=3.0)
        # Idle eligibility = 0.0 -> zero weight change regardless of burst
        w_idle = gate.signed_plasticity_step(1.0, 0.5, 0.8, co_agonist_signal=0.95, signed_contrast=5.0)
        self.assertEqual(w_idle, 1.0)
        # Active eligibility -> positive contrast reinforces, negative contrast depresses
        gate.update_trace(fired=True, dt=1.0)
        w_up = gate.signed_plasticity_step(1.0, 0.5, 0.8, co_agonist_signal=0.9, signed_contrast=2.0)
        w_down = gate.signed_plasticity_step(1.0, 0.5, 0.8, co_agonist_signal=0.9, signed_contrast=-2.0)
        self.assertGreater(w_up, 1.0)
        self.assertLess(w_down, 1.0)


if __name__ == "__main__":
    unittest.main()
