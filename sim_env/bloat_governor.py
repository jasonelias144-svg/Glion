"""Auto-Pruning Bloat Governor that prunes redundant specialists and unused reflexes on BLOAT_WARNING while preserving immune memory."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Set

from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.growth_telemetry import GrowthSnapshot, GrowthTelemetryTracker


@dataclass(frozen=True)
class BloatPruneReport:
    """Telemetry describing an auto-pruning intervention triggered by BLOAT_WARNING."""

    triggered: bool
    regime_before: str
    pruned_specialists: List[str]
    pruned_reflex_keys: List[str]
    counterexamples_before: int
    counterexamples_after: int


class BloatGovernor:
    """Reacts to BLOAT_WARNING by pruning low-utility non-core specialists and zero-hit cache noise."""

    @classmethod
    def enforce(
        cls,
        organism: DevelopmentalOrganism,
        prev_snapshot: GrowthSnapshot,
        curr_snapshot: GrowthSnapshot,
        specialist_hits: Dict[str, int],
        reflex_hits: Dict[str, int],
        protected_slots: Iterable[str] = (),
        utility_threshold: float = 0.25,
        min_hits_scale: int = 2,
    ) -> BloatPruneReport:
        """Prune redundant specialists and unused plan_cache entries if BLOAT_WARNING is active."""
        regime = GrowthTelemetryTracker.classify_regime(prev_snapshot, curr_snapshot)
        ce_before = len(organism.socket_pool.counterexamples)
        if regime != "BLOAT_WARNING":
            return BloatPruneReport(
                triggered=False,
                regime_before=regime,
                pruned_specialists=[],
                pruned_reflex_keys=[],
                counterexamples_before=ce_before,
                counterexamples_after=ce_before,
            )

        protected: Set[str] = set(protected_slots)
        pruned_specs: List[str] = []
        for sid in sorted(list(organism.socket_pool._sockets.keys())):
            if sid in protected:
                continue
            trust = organism.immune_guard.get_trust(sid)
            hits = max(0, int(specialist_hits.get(sid, 0)))
            utility = trust * min(1.0, hits / max(1, min_hits_scale))
            if utility < utility_threshold:
                del organism.socket_pool._sockets[sid]
                pruned_specs.append(sid)

        pruned_reflexes: List[str] = []
        for key in sorted(list(organism.plan_cache.keys())):
            if int(reflex_hits.get(key, 0)) <= 0:
                del organism.plan_cache[key]
                pruned_reflexes.append(key)

        ce_after = len(organism.socket_pool.counterexamples)
        return BloatPruneReport(
            triggered=True,
            regime_before=regime,
            pruned_specialists=pruned_specs,
            pruned_reflex_keys=pruned_reflexes,
            counterexamples_before=ce_before,
            counterexamples_after=ce_after,
        )
