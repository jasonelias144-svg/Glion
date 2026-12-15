"""Connexin hemichannel firewall that dynamically closes gap junctions under severe domain distress."""

from __future__ import annotations

import math
from collections import deque
from typing import Dict, List, Set, Tuple

from chem_lang.chemical_field import ChemicalField
from unified_glial.gap_junction import GapJunctionNetwork


class GapJunctionFirewall:
    """Prevents suppression contagion by exponentially damping and isolating distressed gap junctions."""

    def __init__(
        self,
        distress_threshold: float = 0.75,
        isolate_threshold: float = 1.20,
        closure_sharpness: float = 5.0,
    ) -> None:
        self.distress_threshold = distress_threshold
        self.isolate_threshold = isolate_threshold
        self.closure_sharpness = closure_sharpness

    def effective_conductance(self, base_kappa: float, distress_a: float, distress_b: float) -> float:
        """Compute gated conductance kappa_eff with exponential damping and hard isolation cutoff."""
        peak = max(distress_a, distress_b)
        if peak >= self.isolate_threshold:
            return 0.0
        excess = max(0.0, peak - self.distress_threshold)
        if excess == 0.0:
            return base_kappa
        return base_kappa * math.exp(-self.closure_sharpness * excess)

    def isolated_domains(self, distress_levels: Dict[str, float]) -> Set[str]:
        """Return all domains currently crossing the hard topological isolation threshold."""
        return {d for d, lvl in distress_levels.items() if lvl >= self.isolate_threshold}

    def diffuse_protected_bfs(
        self,
        network: GapJunctionNetwork,
        source_domain: str,
        initial_signal: float,
        distress_levels: Dict[str, float],
    ) -> Dict[str, float]:
        """Run attenuating BFS across gap junctions with connexin hemichannel closure active."""
        reached: Dict[str, float] = {source_domain: initial_signal}
        queue: deque[Tuple[str, float, int]] = deque([(source_domain, initial_signal, 0)])

        while queue:
            current, signal, hops = queue.popleft()
            if hops >= network.max_hops:
                continue
            d_cur = distress_levels.get(current, 0.0)
            for neighbor, base_kappa in network._adj.get(current, []):
                d_nb = distress_levels.get(neighbor, 0.0)
                eff_kappa = self.effective_conductance(base_kappa, d_cur, d_nb)
                propagated = signal * eff_kappa
                if propagated < network.min_signal:
                    continue
                if propagated > reached.get(neighbor, 0.0):
                    reached[neighbor] = propagated
                    queue.append((neighbor, propagated, hops + 1))
        return reached

    def gate_field_conductances(
        self,
        field: ChemicalField,
        base_conductances: Dict[Tuple[str, str], float],
        distress_chem: str = "ADO",
    ) -> Dict[Tuple[str, str], float]:
        """Apply connexin closure directly to a ChemicalField's Laplacian conductances."""
        gated: Dict[Tuple[str, str], float] = {}
        for (a, b), base_kappa in base_conductances.items():
            da = field.get(a, distress_chem)
            db = field.get(b, distress_chem)
            eff = self.effective_conductance(base_kappa, da, db)
            gated[(a, b)] = eff
        field.conductances = dict(gated)
        return gated
