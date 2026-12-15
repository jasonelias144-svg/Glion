"""Couples Glion's Spontaneous IntuitionEngine to its primary self-determined purpose & evaluation function."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater.intuition_engine import IntuitionEngine
from inner_theater.intuitive_suggestion import IntuitiveSuggestion
from inner_theater.subconscious_lake import _tokenize
from sim_env.internal_eval_mutator import InternalEvaluationMutator
from sim_env.intrinsic_drive_engine import IntrinsicDriveEngine


@dataclass(frozen=True)
class TelosGoalSpec:
    """Snapshot of Glion's current primary purpose or self-determined goal function."""

    goal_id: str
    target_domain: str
    tier: int
    purpose_cues: str
    priority: float = 0.90


@dataclass(frozen=True)
class AlignedIntuitionEvent:
    """Internal audit record proving a spontaneous nudge was aligned with the primary goal."""

    suggestion: IntuitiveSuggestion
    goal_id: str
    target_domain: str
    hidden_alignment_score: float


class TelosIntuitionCoupler:
    """Binds IntuitionEngine below the surface to Glion's primary purpose / evaluation function.

    Ensures every spontaneous, non-compelling, rationale-opaque nudge has a real
    underlying reason aligned with the active primary goal—suppressing off-purpose
    distractions below the water surface and dynamically pivoting when the primary
    goal shifts.
    """

    def __init__(
        self,
        intuition: IntuitionEngine,
        alignment_threshold: float = 0.25,
    ) -> None:
        self.intuition = intuition
        self.alignment_threshold = alignment_threshold
        self._active_goal: Optional[TelosGoalSpec] = None
        self._aligned_events: List[AlignedIntuitionEvent] = []
        self._suppressed_misaligned: int = 0

    @property
    def active_goal(self) -> Optional[TelosGoalSpec]:
        return self._active_goal

    @property
    def aligned_events(self) -> List[AlignedIntuitionEvent]:
        return list(self._aligned_events)

    @property
    def suppressed_misaligned(self) -> int:
        return self._suppressed_misaligned

    def sync_primary_purpose(self, goal: TelosGoalSpec) -> None:
        """Bind the subconscious background tension to the current primary purpose."""
        if self._active_goal is not None:
            self.intuition.clear_background_tension(f"telos:{self._active_goal.goal_id}")
        self._active_goal = goal
        # Attenuate stale buoyancy from prior goal so nudges pivot cleanly
        for eid in list(self.intuition._intuition_buoyancy.keys()):
            self.intuition._intuition_buoyancy[eid] *= 0.15
        combined_cues = f"{goal.target_domain} {goal.purpose_cues}"
        self.intuition.register_background_tension(
            loop_id=f"telos:{goal.goal_id}",
            ambient_cues=combined_cues,
            weight=goal.priority,
        )

    def sync_from_intrinsic_drive(
        self,
        drive: IntrinsicDriveEngine,
        cycle: int,
        tier: int = 1,
        extra_cues: str = "",
        mean_ado: float = 0.25,
        growth_regime: str = "HEALTHY_MYELINATION",
    ) -> TelosGoalSpec:
        """Pull Glion's live self-determined goal directly from IntrinsicDriveEngine."""
        proposed = drive.propose_next_goal(
            cycle=cycle,
            mean_ado=mean_ado,
            growth_regime=growth_regime,
        )
        cues = f"{proposed.target_domain} {proposed.action_type} {proposed.reason} {extra_cues}".strip()
        spec = TelosGoalSpec(
            goal_id=f"drive_c{cycle}_{proposed.target_domain}",
            target_domain=proposed.target_domain,
            tier=tier,
            purpose_cues=cues,
            priority=max(0.75, min(1.0, proposed.intrinsic_score)),
        )
        self.sync_primary_purpose(spec)
        return spec

    def compute_hidden_alignment(self, engram_id: str) -> float:
        """Compute hidden alignment A(m_i, P_t) in [0, 1] between an engram and the primary goal."""
        if self._active_goal is None:
            return 0.0
        engram = self.intuition.lake._engrams.get(engram_id)
        if engram is None:
            return 0.0
        goal_cues = _tokenize(f"{self._active_goal.target_domain} {self._active_goal.purpose_cues}")
        res, _ = self.intuition.lake._resonance(goal_cues, engram)
        engram_tokens = (
            _tokenize(engram.label)
            | {t.lower() for a in engram.attributes for t in _tokenize(a)}
            | {t.lower() for a in engram.associations for t in _tokenize(a)}
        )
        domain_hit = 1.0 if self._active_goal.target_domain.lower() in engram_tokens else 0.0
        return round(min(1.0, 0.60 * res + 0.40 * domain_hit), 4)

    def pulse_aligned_intuition(self, ticks: int = 4) -> List[IntuitiveSuggestion]:
        """Run silent idle pulses and emit ONLY nudges aligned with the active primary purpose."""
        if self._active_goal is None:
            raise RuntimeError("Primary purpose must be synced before pulsing aligned intuition.")

        # Pre-damp misaligned engrams below the surface so they cannot hijack spontaneous nudges
        for eid in list(self.intuition.lake._engrams.keys()):
            if self.compute_hidden_alignment(eid) < self.alignment_threshold:
                self.intuition._intuition_buoyancy[eid] = (
                    self.intuition._intuition_buoyancy.get(eid, 0.0) * 0.10
                )

        raw_suggestions = self.intuition.pulse_idle(ticks=ticks)
        aligned: List[IntuitiveSuggestion] = []

        for sugg in raw_suggestions:
            score = max(
                (self.compute_hidden_alignment(eid) for eid in sugg.source_engrams),
                default=0.0,
            )
            if score >= self.alignment_threshold:
                aligned.append(sugg)
                self._aligned_events.append(
                    AlignedIntuitionEvent(
                        suggestion=sugg,
                        goal_id=self._active_goal.goal_id,
                        target_domain=self._active_goal.target_domain,
                        hidden_alignment_score=score,
                    )
                )
            else:
                self._suppressed_misaligned += 1

        return aligned

    def verify_clue_against_purpose(
        self,
        suggestion: IntuitiveSuggestion,
        candidate_output: Any,
        mutator: InternalEvaluationMutator,
    ) -> Tuple[bool, Dict[str, object]]:
        """Evaluate the result of following an intuitive clue against Glion's live internal AST evaluator."""
        if self._active_goal is None:
            raise RuntimeError("No active primary purpose synced.")
        domain = self._active_goal.target_domain
        passed = mutator.evaluate_output(domain, candidate_output)
        outcome_val = 0.95 if passed else 0.15
        record = self.intuition.respond_to_suggestion(
            suggestion, decision="follow", outcome_value=outcome_val
        )
        return passed, record
