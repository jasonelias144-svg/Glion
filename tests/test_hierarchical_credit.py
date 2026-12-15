"""Unit tests for HierarchicalEligibility and cross-order three-factor credit propagation."""

from __future__ import annotations

import unittest

from fractal_chem import FractalNode, HierarchicalEligibility, OrderNSystem


class TestHierarchicalCredit(unittest.TestCase):
    def test_geometric_eligibility_timescales(self) -> None:
        e1 = HierarchicalEligibility(order=1, base_tau_e=3.0, scale_ratio=3.0)
        e2 = HierarchicalEligibility(order=2, base_tau_e=3.0, scale_ratio=3.0)
        e3 = HierarchicalEligibility(order=3, base_tau_e=3.0, scale_ratio=3.0)
        self.assertAlmostEqual(e1.tau_e, 3.0)
        self.assertAlmostEqual(e2.tau_e, 9.0)
        self.assertAlmostEqual(e3.tau_e, 27.0)

    def test_strict_path_isolation_blocks_local_winner_in_losing_cluster(self) -> None:
        slm_a1 = FractalNode("a1", "ca", lambda q: ("win", 0.95))
        slm_b1 = FractalNode("b1", "cb", lambda q: ("local_only", 0.70))
        ca = OrderNSystem("ca", order=2, children={"a1": slm_a1})
        cb = OrderNSystem("cb", order=2, children={"b1": slm_b1})
        meta = OrderNSystem("meta", order=3, children={"ca": ca, "cb": cb})
        meta.internal_field.set_level(meta.internal_domain, "DA", 0.30, sync_baseline=True)

        meta("query")
        self.assertGreater(slm_b1.credit.eligibility, 0.0)
        self.assertEqual(cb.credit.eligibility, 0.0)

        deltas = meta.deliver_macro_reward(da_level=1.20)
        self.assertGreater(deltas["a1"], 0.0)
        self.assertEqual(deltas["b1"], 0.0)

    def test_four_order_delayed_credit_attribution(self) -> None:
        leaf = FractalNode("leaf", "o2", lambda q: ("ok", 0.95))
        o2 = OrderNSystem("o2", order=2, children={"leaf": leaf})
        o3 = OrderNSystem("o3", order=3, children={"o2": o2})
        o4 = OrderNSystem("o4", order=4, children={"o3": o3})
        o4.internal_field.set_level(o4.internal_domain, "DA", 0.25, sync_baseline=True)

        o4("deep_task")
        # Simulate 2 idle turns of decay before delayed reward arrives
        for node in (o4, o3, o2, leaf):
            node.record_causal_share(0.0, dt=1.0)
            node.record_causal_share(0.0, dt=1.0)

        deltas = o4.deliver_macro_reward(da_level=1.15)
        self.assertGreater(deltas["leaf"], 0.0)
        self.assertGreater(leaf.specialist.memory_weight, 1.0)


if __name__ == "__main__":
    unittest.main()
