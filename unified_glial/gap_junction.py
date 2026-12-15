"""Symmetric gap-junction graph with bounded multi-hop BFS diffusion across domains."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Junction:
    """Weighted gap-junction coupling between two astrocytic domains."""

    domain_a: str
    domain_b: str
    conductance: float


class GapJunctionNetwork:
    """Manages domain-to-domain Junction edges and attenuating BFS signal diffusion."""

    def __init__(self, max_hops: int = 2, min_signal: float = 0.05) -> None:
        self.max_hops = max_hops
        self.min_signal = min_signal
        self._adj: Dict[str, List[Tuple[str, float]]] = {}

    def connect(self, domain_a: str, domain_b: str, conductance: float) -> Junction:
        if not 0.0 <= conductance <= 1.0:
            raise ValueError("Conductance must be in [0.0, 1.0].")
        if domain_a == domain_b:
            raise ValueError("Self-junctions are not allowed.")
        self._adj.setdefault(domain_a, []).append((domain_b, conductance))
        self._adj.setdefault(domain_b, []).append((domain_a, conductance))
        return Junction(domain_a, domain_b, conductance)

    def diffuse_bfs(self, source_domain: str, initial_signal: float) -> Dict[str, float]:
        """Propagate an alert/suppression signal across gap junctions via attenuating BFS."""
        reached: Dict[str, float] = {source_domain: initial_signal}
        queue: deque[Tuple[str, float, int]] = deque([(source_domain, initial_signal, 0)])

        while queue:
            current, signal, hops = queue.popleft()
            if hops >= self.max_hops:
                continue
            for neighbor, kappa in self._adj.get(current, []):
                propagated = signal * kappa
                if propagated < self.min_signal:
                    continue
                if propagated > reached.get(neighbor, 0.0):
                    reached[neighbor] = propagated
                    queue.append((neighbor, propagated, hops + 1))
        return reached
