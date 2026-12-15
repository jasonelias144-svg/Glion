"""Weighted horizontal layer topology with Hebbian strengthening, glial pruning, and Newman-Girvan modularity."""

from __future__ import annotations

from collections import deque
from typing import Dict, List, Set, Tuple


class LayerTopology:
    """Manages horizontal nodes, weighted gap-junction edges, glial pruning, and module discovery."""

    def __init__(self) -> None:
        self.nodes: List[str] = []
        self.edges: Dict[Tuple[str, str], float] = {}

    def add_node(self, node_id: str, init_conductance: float = 0.20) -> None:
        """Add a horizontal node and seed weak exploratory synapses to existing peers."""
        if node_id in self.nodes:
            return
        for existing in self.nodes:
            self.set_edge(node_id, existing, init_conductance)
        self.nodes.append(node_id)

    def set_edge(self, a: str, b: str, weight: float) -> None:
        """Set symmetric undirected coupling weight kappa_ij in [0, 1]."""
        if a == b:
            return
        w = min(1.0, max(0.0, weight))
        key = (a, b) if a < b else (b, a)
        if w == 0.0:
            self.edges.pop(key, None)
        else:
            self.edges[key] = w

    def get_edge(self, a: str, b: str) -> float:
        if a == b:
            return 0.0
        key = (a, b) if a < b else (b, a)
        return self.edges.get(key, 0.0)

    def reinforce_coactive(
        self,
        coactive_groups: List[Set[str]],
        hebbian_rate: float = 0.25,
        decay_rate: float = 0.12,
    ) -> None:
        """Strengthen intra-assembly synapses and weaken non-coactive cross-links."""
        updated: Dict[Tuple[str, str], float] = {}
        for (a, b), w in self.edges.items():
            same_group = any(a in grp and b in grp for grp in coactive_groups)
            if same_group:
                new_w = min(1.0, w + hebbian_rate * (1.0 - w))
            else:
                new_w = max(0.0, w * (1.0 - decay_rate))
            updated[(a, b)] = new_w
        self.edges = updated

    def prune_weak_edges(self, min_weight: float = 0.10) -> int:
        """Glial phagocytosis: remove synapses below min_weight and return count pruned."""
        to_remove = [k for k, w in self.edges.items() if w < min_weight]
        for k in to_remove:
            del self.edges[k]
        return len(to_remove)

    def detect_modules(self, strong_threshold: float = 0.25) -> List[List[str]]:
        """Discover task-specific modules as connected components over strong edges (>= strong_threshold)."""
        adj: Dict[str, List[str]] = {n: [] for n in self.nodes}
        for (a, b), w in self.edges.items():
            if w >= strong_threshold:
                adj[a].append(b)
                adj[b].append(a)

        visited: Set[str] = set()
        modules: List[List[str]] = []
        for n in self.nodes:
            if n in visited:
                continue
            comp: List[str] = []
            q: deque[str] = deque([n])
            visited.add(n)
            while q:
                cur = q.popleft()
                comp.append(cur)
                for nb in adj[cur]:
                    if nb not in visited:
                        visited.add(nb)
                        q.append(nb)
            modules.append(sorted(comp))
        return modules

    def compute_modularity(self, modules: List[List[str]] | None = None) -> float:
        """Compute exact Newman-Girvan weighted modularity Q in [-0.5, 1.0]."""
        if not self.edges or len(self.nodes) < 2:
            return 0.0
        mods = modules if modules is not None else self.detect_modules()
        group_of: Dict[str, int] = {}
        for idx, comp in enumerate(mods):
            for n in comp:
                group_of[n] = idx

        strength: Dict[str, float] = {n: 0.0 for n in self.nodes}
        total_w = 0.0
        for (a, b), w in self.edges.items():
            strength[a] += w
            strength[b] += w
            total_w += w

        two_m = 2.0 * total_w
        if two_m <= 0.0:
            return 0.0

        q_sum = 0.0
        for i in self.nodes:
            for j in self.nodes:
                if group_of.get(i) != group_of.get(j):
                    continue
                w_ij = self.get_edge(i, j)
                q_sum += w_ij - (strength[i] * strength[j]) / two_m
        return q_sum / two_m
