"""Unified GlialMemorySystem reconciling glial_memory.py and glial_memory_system.py."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from unified_glial.gap_junction import GapJunctionNetwork
from unified_glial.type_state import TypeState


@dataclass
class StoredFact:
    fact_id: str
    domain: str
    memory_type: str
    content: str
    confidence: float
    utility: float = 1.0


class UnifiedGlialMemorySystem:
    """Single reconciled GlialMemorySystem plugging directly into ChemicalGlialAdapter."""

    def __init__(
        self,
        junctions: GapJunctionNetwork | None = None,
        consult_threshold: float = 0.40,
        max_prune_fraction: float = 0.40,
    ) -> None:
        self.junctions: GapJunctionNetwork = junctions or GapJunctionNetwork()
        self.consult_threshold: float = consult_threshold
        self.max_prune_fraction: float = max_prune_fraction
        self.states: Dict[Tuple[str, str], TypeState] = {}
        self.facts: Dict[str, StoredFact] = {}
        self.promoted_log: List[str] = []

    def get_state(self, domain: str, memory_type: str) -> TypeState:
        key = (domain, memory_type)
        if key not in self.states:
            self.states[key] = TypeState(domain=domain, memory_type=memory_type)
        return self.states[key]

    def add_fact(self, fact: StoredFact) -> None:
        self.facts[fact.fact_id] = fact

    def should_consult(self, domain: str, memory_type: str) -> bool:
        """Branch B consultation gate + Branch A suppression cooldown."""
        state = self.get_state(domain, memory_type)
        return (not state.is_suppressed) and (state.precision >= self.consult_threshold)

    def observe_recall(
        self,
        domain: str,
        memory_type: str,
        helpful: int = 0,
        misses: int = 0,
        irrelevant: int = 0,
        retracted: int = 0,
    ) -> Dict[str, float]:
        """Branch A three-way feedback + Branch B gap-junction diffusion on retractions."""
        state = self.get_state(domain, memory_type)
        state.record_outcome(helpful=helpful, misses=misses, irrelevant=irrelevant, retracted=retracted)

        diffused: Dict[str, float] = {}
        if retracted > 0:
            diffused = self.junctions.diffuse_bfs(domain, initial_signal=float(retracted))
            for nb_domain, strength in diffused.items():
                if nb_domain != domain and strength >= 0.40:
                    nb_state = self.get_state(nb_domain, memory_type)
                    nb_state.suppression_cooldown = max(nb_state.suppression_cooldown, 1)
        return diffused

    def recall(self, query: str, domain: str, min_confidence: float = 0.55) -> List[StoredFact]:
        """Direct interface expected by ChemicalGlialAdapter.recall()."""
        q_tokens = set(query.lower().split())
        matches: List[StoredFact] = []
        for fact in self.facts.values():
            if fact.domain != domain:
                continue
            if not self.should_consult(domain, fact.memory_type):
                continue
            if fact.confidence < min_confidence:
                continue
            if not q_tokens or q_tokens.intersection(fact.content.lower().split()):
                matches.append(fact)
        matches.sort(key=lambda f: f.confidence, reverse=True)
        return matches

    def promote(self, fact: StoredFact | str, domain: str) -> None:
        """Direct interface expected by ChemicalGlialAdapter.maybe_promote()."""
        if isinstance(fact, StoredFact):
            self.facts[fact.fact_id] = fact
            self.promoted_log.append(f"{domain}:{fact.fact_id}")
        else:
            fid = f"promoted_{len(self.promoted_log) + 1}"
            self.facts[fid] = StoredFact(fid, domain, "factual", fact, confidence=0.85)
            self.promoted_log.append(f"{domain}:{fact}")

    def prune_domain(self, domain: str) -> List[str]:
        """Viticulture/bonsai pruning: cap removed fraction at max_prune_fraction."""
        domain_facts = [f for f in self.facts.values() if f.domain == domain]
        if len(domain_facts) <= 1:
            return []
        domain_facts.sort(key=lambda f: f.utility * f.confidence)
        max_remove = max(1, int(len(domain_facts) * self.max_prune_fraction))
        removed: List[str] = []
        for fact in domain_facts[:max_remove]:
            if fact.utility < 0.50:
                del self.facts[fact.fact_id]
                removed.append(fact.fact_id)
        return removed

    def tick_cooldowns(self) -> None:
        for state in self.states.values():
            state.tick()
