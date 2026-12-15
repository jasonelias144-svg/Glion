"""Developmental 5-phase LayerGrowthController driving horizontal saturation -> modularization -> vertical emergence."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Set

from fractal_chem.homeostatic_membrane import HomeostaticMembrane
from fractal_chem.layer_topology import LayerTopology


class GrowthPhase(str, Enum):
    """Five developmental stages of a self-organizing cortical/OSI layer."""

    HORIZONTAL_EXPANSION = "horizontal_expansion"
    GLIAL_PRUNING = "glial_pruning"
    MODULARIZATION = "modularization"
    SYSTEM_COORDINATION = "system_coordination"
    VERTICAL_EMERGENCE = "vertical_emergence"


@dataclass(frozen=True)
class LayerSnapshot:
    """Telemetry emitted at each developmental tick."""

    order: int
    phase: GrowthPhase
    node_count: int
    horizontal_efficiency: float
    modularity_q: float
    module_count: int
    edges_pruned: int
    emerged_layer_order: Optional[int] = None


class LayerGrowthController:
    """Orchestrates Chklovskii wiring saturation, glial modularization, and OSI-style vertical layer genesis."""

    def __init__(
        self,
        order: int,
        wiring_cost_c: float = 0.05,
        wiring_exponent_alpha: float = 1.80,
        saturation_epsilon: float = 0.05,
        modularity_threshold: float = 0.35,
        vertical_stress_threshold: float = 0.70,
        stress_patience: int = 2,
    ) -> None:
        self.order = order
        self.wiring_cost_c = wiring_cost_c
        self.wiring_exponent_alpha = wiring_exponent_alpha
        self.saturation_epsilon = saturation_epsilon
        self.modularity_threshold = modularity_threshold
        self.vertical_stress_threshold = vertical_stress_threshold
        self.stress_patience = stress_patience

        self.topology = LayerTopology()
        self.phase: GrowthPhase = GrowthPhase.HORIZONTAL_EXPANSION
        self._high_stress_steps: int = 0
        self.upper_membrane: Optional[HomeostaticMembrane] = None
        self.emerged_modules: List[List[str]] = []

    def horizontal_efficiency(self, n_nodes: int) -> float:
        """Chklovskii wiring-economy curve: eta_H(N) = N / (1 + c_w * N^alpha)."""
        if n_nodes <= 0:
            return 0.0
        return n_nodes / (1.0 + self.wiring_cost_c * (n_nodes ** self.wiring_exponent_alpha))

    def marginal_horizontal_gain(self) -> float:
        """Marginal efficiency gain from adding one more horizontal node."""
        n = len(self.topology.nodes)
        return self.horizontal_efficiency(n + 1) - self.horizontal_efficiency(n)

    def step(
        self,
        demand_active: bool = True,
        coactive_groups: Optional[List[Set[str]]] = None,
        inter_module_stress: float = 0.0,
    ) -> LayerSnapshot:
        """Advance one developmental tick and return telemetry snapshot."""
        pruned = 0
        emerged_order: Optional[int] = None

        if self.phase == GrowthPhase.HORIZONTAL_EXPANSION:
            if demand_active and self.marginal_horizontal_gain() >= self.saturation_epsilon:
                new_id = f"L{self.order}_n{len(self.topology.nodes) + 1}"
                self.topology.add_node(new_id)
            else:
                self.phase = GrowthPhase.GLIAL_PRUNING

        elif self.phase == GrowthPhase.GLIAL_PRUNING:
            if coactive_groups:
                self.topology.reinforce_coactive(coactive_groups)
            pruned = self.topology.prune_weak_edges(min_weight=0.12)
            mods = self.topology.detect_modules(strong_threshold=0.30)
            q_val = self.topology.compute_modularity(mods)
            if len(mods) >= 2 and q_val >= self.modularity_threshold:
                self.emerged_modules = mods
                self.phase = GrowthPhase.MODULARIZATION

        elif self.phase == GrowthPhase.MODULARIZATION:
            # Modules crystallized; enter systemic inter-module coordination phase
            self.emerged_modules = self.topology.detect_modules(strong_threshold=0.30)
            self.phase = GrowthPhase.SYSTEM_COORDINATION

        elif self.phase == GrowthPhase.SYSTEM_COORDINATION:
            if inter_module_stress >= self.vertical_stress_threshold:
                self._high_stress_steps += 1
            else:
                self._high_stress_steps = max(0, self._high_stress_steps - 1)

            if self._high_stress_steps >= self.stress_patience:
                self.phase = GrowthPhase.VERTICAL_EMERGENCE
                self.upper_membrane = HomeostaticMembrane()
                emerged_order = self.order + 1

        mods = self.topology.detect_modules(strong_threshold=0.30)
        q_val = self.topology.compute_modularity(mods)
        n = len(self.topology.nodes)

        return LayerSnapshot(
            order=self.order,
            phase=self.phase,
            node_count=n,
            horizontal_efficiency=self.horizontal_efficiency(n),
            modularity_q=q_val,
            module_count=len(mods),
            edges_pruned=pruned,
            emerged_layer_order=emerged_order,
        )
