"""Chemically-modulated Order-1 tier router balancing NE/ACh escalation, ADO fatigue throttling, and immune failover."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from chem_lang import ChemicalField, CoreLexicon, DopamineImmuneGuard, Receptor
from fractal_chem.epistemic_status import EpistemicStatus
from fractal_chem.specialist_socket_pool import Order1SocketPool


@dataclass(frozen=True)
class RoutingDecision:
    """Explainable routing choice emitted by ChemicalTierRouter."""

    domain: str
    selected_specialist_id: Optional[str]
    selected_tier: str
    score: float
    escalation_pressure: float
    fatigue_pressure: float
    cache_reflex_hit: bool
    status: EpistemicStatus
    reason: str


class ChemicalTierRouter:
    """Routes domain queries across registered Order-1 HotSwappableSockets using live NE/ACh/ADO + immune state."""

    TIER_CAPABILITY: Dict[str, float] = {
        "lightweight": 0.35,
        "midweight": 0.65,
        "frontier": 1.00,
    }

    def __init__(
        self,
        receptors: Dict[str, Receptor] | None = None,
    ) -> None:
        self.receptors: Dict[str, Receptor] = receptors or CoreLexicon.default_receptors()

    def select(
        self,
        domain: str,
        query: str,
        candidate_ids: List[str],
        field: ChemicalField,
        socket_pool: Order1SocketPool,
        immune_guard: DopamineImmuneGuard,
        plan_cache: Dict[str, str] | None = None,
    ) -> RoutingDecision:
        """Choose the optimal eligible Order-1 specialist slot or reflex bypass for (domain, query)."""
        # 1. Reflex cache bypass before spending any Order-1 compute
        if plan_cache is not None and query in plan_cache:
            return RoutingDecision(
                domain=domain,
                selected_specialist_id=None,
                selected_tier="reflex_cache",
                score=1.0,
                escalation_pressure=0.0,
                fatigue_pressure=0.0,
                cache_reflex_hit=True,
                status=EpistemicStatus.OK,
                reason="compiled_plan_cache_reflex_bypass",
            )

        # 2. Sense live chemical pressures via paired receptors
        ne_sig = self.receptors["alpha1"].sense(field.get(domain, "NE"), field.get_baseline(domain, "NE"))
        ach_sig = self.receptors["nAChR"].sense(field.get(domain, "ACh"), field.get_baseline(domain, "ACh"))
        ado_sig = self.receptors["A1"].sense(field.get(domain, "ADO"), field.get_baseline(domain, "ADO"))

        escalation = 0.5 * (ne_sig + ach_sig)
        fatigue = ado_sig

        # 3. Filter candidates through immune quarantine & non-prunable counterexample memory
        scored: List[Tuple[float, str, str]] = []
        for sid in candidate_ids:
            if not socket_pool.has_socket(sid):
                continue
            if immune_guard.is_quarantined(sid):
                continue
            if socket_pool.counterexamples.is_blocked(sid, domain, query):
                continue

            sock = socket_pool.get_socket(sid)
            cap = sock.capability
            trust = immune_guard.get_trust(sid)
            tier_cap = self.TIER_CAPABILITY.get(cap.tier, 0.50)

            utility = trust * ((0.25 + 1.25 * escalation) * tier_cap - (0.60 + 1.40 * fatigue) * cap.metabolic_cost)
            scored.append((utility, sid, cap.tier))

        if not scored:
            return RoutingDecision(
                domain=domain,
                selected_specialist_id=None,
                selected_tier="none",
                score=0.0,
                escalation_pressure=escalation,
                fatigue_pressure=fatigue,
                cache_reflex_hit=False,
                status=EpistemicStatus.QUARANTINED,
                reason="all_candidates_quarantined_or_blocked",
            )

        scored.sort(key=lambda item: item[0], reverse=True)
        best_score, best_sid, best_tier = scored[0]

        if escalation >= 0.45 and fatigue < 0.50:
            reason = "ne_ach_surprise_escalation"
        elif fatigue >= 0.50:
            reason = "ado_fatigue_metabolic_throttle"
        else:
            reason = "calm_efficient_routing"

        return RoutingDecision(
            domain=domain,
            selected_specialist_id=best_sid,
            selected_tier=best_tier,
            score=best_score,
            escalation_pressure=escalation,
            fatigue_pressure=fatigue,
            cache_reflex_hit=False,
            status=EpistemicStatus.OK,
            reason=reason,
        )
