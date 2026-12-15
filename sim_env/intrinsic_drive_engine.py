"""Intrinsic Drive Engine enabling Glion to self-set goals and internally mutate its own valuation weights without external prompts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple


@dataclass(frozen=True)
class InternalValuation:
    """Glion's self-mutable internal reward weighting vector (sums to 1.0)."""

    w_learning_progress: float
    w_curiosity: float
    w_efficiency: float
    w_imagination: float
    rationale: str


@dataclass(frozen=True)
class SelfProposedGoal:
    """An internally generated goal and action chosen by Glion with zero external instructions."""

    cycle: int
    action_type: str  # "EXPLORE_FRONTIER" | "IMAGINE_SYNTHESIS" | "MYELINATE_AND_PRUNE" | "SLEEP_CONSOLIDATE"
    target_domain: str
    intrinsic_score: float
    valuation: InternalValuation
    reason: str


class IntrinsicDriveEngine:
    """Drives autonomous action from within via curiosity, learning progress, boredom, imagination, and self-mutable valuation."""

    def __init__(self, initial_domains: Sequence[str]) -> None:
        self.mastery: Dict[str, float] = {d: 0.35 for d in initial_domains}
        self.prev_mastery: Dict[str, float] = {d: 0.35 for d in initial_domains}
        self.stagnation: Dict[str, int] = {d: 0 for d in initial_domains}
        self.valuation = InternalValuation(
            w_learning_progress=0.40,
            w_curiosity=0.35,
            w_efficiency=0.15,
            w_imagination=0.10,
            rationale="initial_balanced_curiosity",
        )
        self.valuation_history: List[InternalValuation] = [self.valuation]
        self.synthesized_goals: List[str] = []

    def record_outcome(self, domain: str, new_mastery: float) -> None:
        """Update internal mastery estimate and stagnation counter for a domain."""
        if domain not in self.mastery:
            self.mastery[domain] = 0.25
            self.prev_mastery[domain] = 0.25
            self.stagnation[domain] = 0
        old = self.mastery[domain]
        clamped = min(1.0, max(0.0, new_mastery))
        self.prev_mastery[domain] = old
        self.mastery[domain] = clamped
        if abs(clamped - old) < 0.03:
            self.stagnation[domain] += 1
        else:
            self.stagnation[domain] = 0

    def adapt_valuation(self, mean_ado: float, growth_regime: str) -> InternalValuation:
        """Internally rewrite Glion's own reward weights in response to boredom, bloat, fatigue, or active learning."""
        all_mastered = bool(self.mastery) and all(m >= 0.90 for m in self.mastery.values())

        if growth_regime == "BLOAT_WARNING" or mean_ado >= 0.85:
            new_val = InternalValuation(
                w_learning_progress=0.15,
                w_curiosity=0.10,
                w_efficiency=0.65,
                w_imagination=0.10,
                rationale="internal_shift_toward_efficiency_and_pruning",
            )
        elif all_mastered:
            new_val = InternalValuation(
                w_learning_progress=0.15,
                w_curiosity=0.20,
                w_efficiency=0.10,
                w_imagination=0.55,
                rationale="boredom_detected_internal_shift_toward_imagination",
            )
        else:
            new_val = InternalValuation(
                w_learning_progress=0.45,
                w_curiosity=0.35,
                w_efficiency=0.10,
                w_imagination=0.10,
                rationale="active_frontier_learning_progress",
            )

        if new_val != self.valuation:
            self.valuation = new_val
            self.valuation_history.append(new_val)
        return self.valuation

    def score_domain(self, domain: str, domain_cost: float = 0.20) -> float:
        """Compute R_int(d, t) under Glion's current self-mutable internal valuation weights."""
        p = self.mastery.get(domain, 0.35)
        lp = max(0.0, p - self.prev_mastery.get(domain, p))
        curiosity = 4.0 * p * (1.0 - p)  # Goldilocks peak at p = 0.50
        eff = max(0.0, 1.0 - domain_cost)
        imag = 1.0 if p < 0.30 else 0.20
        v = self.valuation
        return (
            v.w_learning_progress * lp
            + v.w_curiosity * curiosity
            + v.w_efficiency * eff
            + v.w_imagination * imag
        )

    def propose_next_goal(
        self,
        cycle: int,
        mean_ado: float,
        growth_regime: str,
        synthesis_candidates: Sequence[Tuple[str, str]] = (("math", "code"), ("code", "planning")),
    ) -> SelfProposedGoal:
        """Autonomously select the next internal goal and action with zero external prompts."""
        val = self.adapt_valuation(mean_ado=mean_ado, growth_regime=growth_regime)

        if mean_ado >= 0.85:
            return SelfProposedGoal(
                cycle=cycle,
                action_type="SLEEP_CONSOLIDATE",
                target_domain="all",
                intrinsic_score=val.w_efficiency,
                valuation=val,
                reason="homeostatic_ado_threshold_reached",
            )

        if growth_regime == "BLOAT_WARNING":
            return SelfProposedGoal(
                cycle=cycle,
                action_type="MYELINATE_AND_PRUNE",
                target_domain="all",
                intrinsic_score=val.w_efficiency,
                valuation=val,
                reason="internal_efficiency_drive_pruning_bloat",
            )

        all_mastered = bool(self.mastery) and all(m >= 0.90 for m in self.mastery.values())
        if all_mastered:
            # Imagination drive: synthesize a brand-new composite frontier domain from two mastered domains
            for d1, d2 in synthesis_candidates:
                synth = f"synth_{d1}_x_{d2}"
                if synth not in self.mastery:
                    self.mastery[synth] = 0.20
                    self.prev_mastery[synth] = 0.20
                    self.stagnation[synth] = 0
                    self.synthesized_goals.append(synth)
                    return SelfProposedGoal(
                        cycle=cycle,
                        action_type="IMAGINE_SYNTHESIS",
                        target_domain=synth,
                        intrinsic_score=val.w_imagination,
                        valuation=val,
                        reason=f"all_known_domains_mastered_invented_{synth}",
                    )

        # Otherwise pursue the highest intrinsic-value frontier domain
        scored = sorted(
            ((self.score_domain(d), d) for d in sorted(self.mastery.keys())),
            key=lambda x: (-x[0], x[1]),
        )
        best_score, best_dom = scored[0]
        return SelfProposedGoal(
            cycle=cycle,
            action_type="EXPLORE_FRONTIER",
            target_domain=best_dom,
            intrinsic_score=best_score,
            valuation=val,
            reason=f"highest_intrinsic_drive_on_{best_dom}",
        )
