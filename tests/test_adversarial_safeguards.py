"""Unit tests for DopamineImmuneGuard and GapJunctionFirewall adversarial safeguards."""

from __future__ import annotations

import unittest

from chem_lang import ChemicalField, CoreLexicon, DopamineImmuneGuard
from unified_glial import GapJunctionFirewall, GapJunctionNetwork


class TestAdversarialSafeguards(unittest.TestCase):
    def test_calibrated_specialist_never_penalized(self) -> None:
        guard = DopamineImmuneGuard()
        verdict = guard.evaluate("s1", reported_confidence=0.85, external_verification=0.80, raw_da_contrast=0.70)
        self.assertEqual(verdict.hallucination_error, 0.0)
        self.assertEqual(verdict.trust_score, 1.0)
        self.assertAlmostEqual(verdict.effective_da_contrast, 0.70)
        self.assertFalse(verdict.quarantined)

    def test_hallucinating_specialist_quarantined_and_inverted(self) -> None:
        guard = DopamineImmuneGuard()
        for _ in range(3):
            verdict = guard.evaluate("bad", reported_confidence=0.95, external_verification=0.05, raw_da_contrast=0.90)
        self.assertTrue(verdict.quarantined)
        self.assertLess(verdict.effective_da_contrast, 0.0)
        self.assertTrue(guard.is_quarantined("bad"))

    def test_slow_rehabilitation_after_single_slip(self) -> None:
        guard = DopamineImmuneGuard()
        v1 = guard.evaluate("s2", reported_confidence=0.90, external_verification=0.20, raw_da_contrast=0.50)
        t_after_slip = v1.trust_score
        v2 = guard.evaluate("s2", reported_confidence=0.80, external_verification=0.85, raw_da_contrast=0.50)
        self.assertGreater(v2.trust_score, t_after_slip)
        self.assertLess(v2.trust_score, 1.0)

    def test_firewall_exponential_damping_and_hard_cutoff(self) -> None:
        fw = GapJunctionFirewall(distress_threshold=0.75, isolate_threshold=1.20, closure_sharpness=5.0)
        self.assertAlmostEqual(fw.effective_conductance(0.80, 0.50, 0.20), 0.80)
        damped = fw.effective_conductance(0.80, 0.95, 0.20)
        self.assertGreater(damped, 0.0)
        self.assertLess(damped, 0.40)
        self.assertEqual(fw.effective_conductance(0.80, 1.25, 0.20), 0.0)

    def test_firewall_blocks_contagion_but_allows_normal_bfs(self) -> None:
        net = GapJunctionNetwork(max_hops=2)
        net.connect("a", "b", conductance=0.80)
        net.connect("b", "c", conductance=0.80)
        fw = GapJunctionFirewall()

        blocked = fw.diffuse_protected_bfs(net, "a", 1.80, {"a": 1.80, "b": 0.1, "c": 0.1})
        self.assertEqual(list(blocked.keys()), ["a"])

        allowed = fw.diffuse_protected_bfs(net, "a", 0.50, {"a": 0.50, "b": 0.1, "c": 0.1})
        self.assertIn("b", allowed)
        self.assertIn("c", allowed)

    def test_firewall_field_gating_preserves_euler_stability(self) -> None:
        field = ChemicalField(["a", "b"], CoreLexicon.DEFAULT_TAUS)
        base = {("a", "b"): 0.35, ("b", "a"): 0.35}
        field.set_level("a", "ADO", 1.50)
        field.set_level("b", "ADO", 0.10)
        fw = GapJunctionFirewall()
        gated = fw.gate_field_conductances(field, base, distress_chem="ADO")
        self.assertEqual(gated[("a", "b")], 0.0)
        self.assertTrue(field.check_euler_stability(dt=0.5))


if __name__ == "__main__":
    unittest.main()
