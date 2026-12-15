"""Unit tests for LayerTopology and LayerGrowthController developmental phase transitions."""

from __future__ import annotations

import unittest

from fractal_chem import GrowthPhase, LayerGrowthController, LayerTopology


class TestLayerGrowth(unittest.TestCase):
    def test_chklovskii_efficiency_peaks_and_declines(self) -> None:
        ctrl = LayerGrowthController(order=1, wiring_cost_c=0.05, wiring_exponent_alpha=1.80)
        efficiencies = [ctrl.horizontal_efficiency(n) for n in range(1, 10)]
        peak_idx = efficiencies.index(max(efficiencies))
        self.assertGreater(peak_idx, 2)
        self.assertLess(efficiencies[-1], efficiencies[peak_idx])

    def test_modularity_flat_clique_vs_two_modules(self) -> None:
        topo = LayerTopology()
        for n in ["a1", "a2", "b1", "b2"]:
            topo.add_node(n, init_conductance=0.50)
        # Single uniform clique -> modularity Q == 0
        self.assertAlmostEqual(topo.compute_modularity(), 0.0, places=6)

        # Prune cross-edges to leave two disjoint modules -> Q == 0.5
        topo.set_edge("a1", "b1", 0.0)
        topo.set_edge("a1", "b2", 0.0)
        topo.set_edge("a2", "b1", 0.0)
        topo.set_edge("a2", "b2", 0.0)
        mods = topo.detect_modules(strong_threshold=0.30)
        self.assertEqual(len(mods), 2)
        self.assertAlmostEqual(topo.compute_modularity(mods), 0.50, places=6)

    def test_no_premature_vertical_emergence_without_modularization(self) -> None:
        ctrl = LayerGrowthController(order=1)
        # Even under high inter-module stress, horizontal expansion must saturate & modularize first
        for _ in range(4):
            snap = ctrl.step(demand_active=True, inter_module_stress=0.99)
            self.assertIsNone(snap.emerged_layer_order)
            self.assertEqual(snap.phase, GrowthPhase.HORIZONTAL_EXPANSION)

    def test_full_five_phase_transition_to_vertical_emergence(self) -> None:
        ctrl = LayerGrowthController(order=1)
        while ctrl.phase == GrowthPhase.HORIZONTAL_EXPANSION:
            ctrl.step(demand_active=True)
        self.assertEqual(ctrl.phase, GrowthPhase.GLIAL_PRUNING)

        half = len(ctrl.topology.nodes) // 2
        ga = set(ctrl.topology.nodes[:half])
        gb = set(ctrl.topology.nodes[half:])
        for _ in range(15):
            ctrl.step(coactive_groups=[ga, gb])
            if ctrl.phase == GrowthPhase.SYSTEM_COORDINATION:
                break
        self.assertEqual(ctrl.phase, GrowthPhase.SYSTEM_COORDINATION)

        ctrl.step(inter_module_stress=0.85)
        final_snap = ctrl.step(inter_module_stress=0.85)
        self.assertEqual(final_snap.phase, GrowthPhase.VERTICAL_EMERGENCE)
        self.assertEqual(final_snap.emerged_layer_order, 2)
        self.assertIsNotNone(ctrl.upper_membrane)


if __name__ == "__main__":
    unittest.main()
