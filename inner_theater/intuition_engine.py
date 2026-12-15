"""Spontaneous intuition engine generating unprompted, non-compelling clues from background drift."""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

from inner_theater.fractal_canvas import FractalCanvas
from inner_theater.interior_monologue import InteriorMonologue
from inner_theater.intuitive_suggestion import IntuitiveSuggestion
from inner_theater.subconscious_lake import SubconsciousMemoryLake, _tokenize


class IntuitionEngine:
    """Default background mode of Glion's subconscious memory lake.

    Even when no conscious query is issued, the IntuitionEngine couples idle
    FractalCanvas phase drift with silent background tensions (unresolved open
    loops) and learned clue-significance priors. Occasionally a non-compelling
    `IntuitiveSuggestion` surfaces 'out of nowhere' into conscious awareness.

    The conscious agent is never compelled to act on a suggestion: it may follow
    the clue into PreActionGate simulation, defer it, or ignore it altogether.
    """

    def __init__(
        self,
        lake: SubconsciousMemoryLake,
        canvas: FractalCanvas,
        monologue: InteriorMonologue,
        intuition_threshold: float = 0.62,
        drift_gain: float = 0.14,
        prior_lr: float = 0.25,
    ) -> None:
        self.lake = lake
        self.canvas = canvas
        self.monologue = monologue
        self.intuition_threshold = intuition_threshold
        self.drift_gain = drift_gain
        self.prior_lr = prior_lr

        # Hidden below-surface state (never exposed to InteriorMonologue)
        self._background_tensions: Dict[str, Tuple[set[str], float]] = {}
        self._intuition_buoyancy: Dict[str, float] = {}
        self._significance_prior: Dict[str, float] = {}
        self._emitted_suggestions: List[IntuitiveSuggestion] = []
        self._responses: List[Dict[str, object]] = []
        self._pulse_count: int = 0

    @property
    def emitted_suggestions(self) -> List[IntuitiveSuggestion]:
        return list(self._emitted_suggestions)

    @property
    def responses(self) -> List[Dict[str, object]]:
        return list(self._responses)

    def significance_prior(self, engram_id: str) -> float:
        return self._significance_prior.get(engram_id, 0.55)

    def register_background_tension(self, loop_id: str, ambient_cues: str, weight: float = 0.8) -> None:
        """Register an unresolved open loop silently below the surface."""
        self._background_tensions[loop_id] = (_tokenize(ambient_cues), max(0.0, min(1.0, weight)))

    def clear_background_tension(self, loop_id: str) -> None:
        self._background_tensions.pop(loop_id, None)

    def pulse_idle(self, ticks: int = 1) -> List[IntuitiveSuggestion]:
        """Advance idle fractal drift and silently check for spontaneous intuitive clues.

        Requires ZERO conscious query. Returns any non-compelling suggestions that
        spontaneously breach `intuition_threshold`.
        """
        new_suggestions: List[IntuitiveSuggestion] = []

        # Aggregate all silent background tension cues
        bg_cues: set[str] = set()
        max_weight = 0.0
        for cues, w in self._background_tensions.values():
            bg_cues |= cues
            max_weight = max(max_weight, w)

        for _ in range(max(1, ticks)):
            self._pulse_count += 1
            # Advance the autonomous fractal tapestry while idle
            self.canvas.step_idle(dt=0.40, decay_attention=0.25)
            canvas_entropy = self.canvas.spatial_entropy()

            engrams = self.lake._engrams
            links = self.lake._links
            next_b: Dict[str, float] = {}

            for idx, (eid, engram) in enumerate(engrams.items()):
                prior = self.significance_prior(eid)
                res, _ = self.lake._resonance(bg_cues, engram) if bg_cues else (0.0, ())

                spread = 0.0
                for neighbor_id, w in links.get(eid, {}).items():
                    spread += w * self._intuition_buoyancy.get(neighbor_id, 0.0)

                # Deterministic phase-coupled perturbation from the idle fractal canvas
                phase = self._pulse_count * 0.73 + (idx + 1) * 1.6180339887
                drift = 0.5 * (1.0 + math.sin(phase + canvas_entropy)) * self.drift_gain

                b = (
                    0.82 * self._intuition_buoyancy.get(eid, 0.0)
                    + 0.52 * max_weight * res * prior
                    + 0.22 * spread
                    + drift * prior
                )
                next_b[eid] = min(1.4, b)

            self._intuition_buoyancy = next_b

            # Emit at most one spontaneous suggestion per idle pulse (non-overwhelming)
            ranked = sorted(self._intuition_buoyancy.items(), key=lambda kv: kv[1], reverse=True)
            for eid, b_val in ranked:
                if b_val >= self.intuition_threshold:
                    engram = engrams[eid]
                    # Refractory drop so the same intuition doesn't spam
                    self._intuition_buoyancy[eid] *= 0.15
                    action_slug = "explore_" + engram.engram_id.replace("engram_", "")
                    sugg = IntuitiveSuggestion(
                        suggestion_id=f"intuit:{self._pulse_count}:{eid}",
                        suggested_action=action_slug,
                        clue_label=engram.label,
                        source_engrams=(eid,),
                        confidence_feel=round(min(0.99, b_val / 1.1), 3),
                        focal_points=(engram.focal_point,),
                        compelling=False,
                        rationale_opaque=True,
                    )
                    self._emitted_suggestions.append(sugg)
                    new_suggestions.append(sugg)

                    # Soft, non-hijacking shimmer on the fractal canvas (attention=0.45)
                    self.canvas.project_scene(
                        label=f"intuition:{engram.label}",
                        focal_points=[engram.focal_point],
                        attention=0.45,
                        dt=0.08,
                    )
                    # Notice: opaque rationale — monologue sees the clue, NOT why it arose
                    self.monologue.speak_internally(
                        role="intuition",
                        text=(
                            f"Unprompted hunch: maybe '{sugg.suggested_action}' "
                            f"('{sugg.clue_label}', feel={sugg.confidence_feel:.2f}) — optional clue."
                        ),
                        chemicals={"ACh": 0.60, "NE": 0.45, "DA": 0.72, "5-HT": 0.55},
                    )
                    break

        return new_suggestions

    def respond_to_suggestion(
        self,
        suggestion: IntuitiveSuggestion,
        decision: str,
        outcome_value: Optional[float] = None,
    ) -> Dict[str, object]:
        """Record conscious autonomy ('follow' | 'defer' | 'ignore') and update clue significance."""
        if decision not in {"follow", "defer", "ignore"}:
            raise ValueError("Decision must be 'follow', 'defer', or 'ignore'.")

        updated_priors: Dict[str, float] = {}
        if decision == "follow" and outcome_value is not None:
            clamped = max(0.0, min(1.0, outcome_value))
            for eid in suggestion.source_engrams:
                old = self.significance_prior(eid)
                new = (1.0 - self.prior_lr) * old + self.prior_lr * clamped
                self._significance_prior[eid] = round(new, 4)
                updated_priors[eid] = self._significance_prior[eid]

        record: Dict[str, object] = {
            "suggestion_id": suggestion.suggestion_id,
            "suggested_action": suggestion.suggested_action,
            "decision": decision,
            "outcome_value": outcome_value,
            "updated_priors": updated_priors,
        }
        self._responses.append(record)
        return record
