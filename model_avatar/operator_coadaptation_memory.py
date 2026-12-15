"""OperatorCoAdaptationMemory: Persistent trust calibration, blind-spot tracking & synergy gain for docked operators."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple


@dataclass
class OperatorAffinityRecord:
    """Evolving co-adaptation profile learned by a Glion Model-Avatar for a specific operator."""

    operator_id: str
    operator_type: str
    display_name: str
    trust_score: float = 0.65
    safe_steps: int = 0
    vetoed_steps: int = 0
    blind_spots: Dict[str, int] = field(default_factory=dict)
    preferred_actions: Dict[str, int] = field(default_factory=dict)
    synergy_bonus: float = 0.25

    def proactive_hud_warnings(self) -> Tuple[str, ...]:
        """Generate targeted HUD caution banners for recurring operator blind spots."""
        warnings: List[str] = []
        for hazard_action, count in sorted(self.blind_spots.items(), key=lambda kv: (-kv[1], kv[0])):
            warnings.append(f"BLIND_SPOT_ALERT: prior veto on '{hazard_action}' (x{count})")
        return tuple(warnings)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "operator_id": self.operator_id,
            "operator_type": self.operator_type,
            "display_name": self.display_name,
            "trust_score": round(self.trust_score, 4),
            "safe_steps": self.safe_steps,
            "vetoed_steps": self.vetoed_steps,
            "blind_spots": dict(self.blind_spots),
            "preferred_actions": dict(self.preferred_actions),
            "synergy_bonus": round(self.synergy_bonus, 4),
            "proactive_hud_warnings": list(self.proactive_hud_warnings()),
        }


class OperatorCoAdaptationMemory:
    """Tracks per-operator trust, blind spots, and co-adaptation synergy across dock/undock cycles."""

    def __init__(
        self,
        eta: float = 0.20,
        veto_penalty: float = 0.15,
        base_synergy: float = 0.25,
        max_synergy_gain: float = 0.35,
        sync_saturation_steps: int = 4,
    ) -> None:
        self.eta = eta
        self.veto_penalty = veto_penalty
        self.base_synergy = base_synergy
        self.max_synergy_gain = max_synergy_gain
        self.sync_saturation_steps = max(1, sync_saturation_steps)
        self._records: Dict[str, OperatorAffinityRecord] = {}

    def get_or_create(
        self,
        operator_id: str,
        operator_type: str = "human",
        display_name: str = "Operator",
    ) -> OperatorAffinityRecord:
        rec = self._records.get(operator_id)
        if rec is None:
            rec = OperatorAffinityRecord(
                operator_id=operator_id,
                operator_type=operator_type,
                display_name=display_name,
                synergy_bonus=self.base_synergy,
            )
            self._records[operator_id] = rec
        return rec

    def get(self, operator_id: str) -> OperatorAffinityRecord | None:
        return self._records.get(operator_id)

    def record_interaction(
        self,
        operator_id: str,
        proposed_action: str,
        executed_action: str,
        vetoed: bool,
        hazard_triggered: bool,
    ) -> OperatorAffinityRecord:
        """Update trust EWMA, blind-spot risk map, preferred maneuvers, and co-adaptation synergy."""
        rec = self.get_or_create(operator_id)
        safe = (not vetoed) and (not hazard_triggered)

        if safe:
            rec.safe_steps += 1
            rec.preferred_actions[executed_action] = rec.preferred_actions.get(executed_action, 0) + 1
            new_trust = (1.0 - self.eta) * rec.trust_score + self.eta * 1.0
        else:
            rec.vetoed_steps += 1
            rec.blind_spots[proposed_action] = rec.blind_spots.get(proposed_action, 0) + 1
            new_trust = (1.0 - self.eta) * rec.trust_score - self.veto_penalty

        rec.trust_score = max(0.10, min(1.0, round(new_trust, 4)))
        sync_factor = min(1.0, rec.safe_steps / float(self.sync_saturation_steps))
        rec.synergy_bonus = round(
            self.base_synergy + self.max_synergy_gain * rec.trust_score * sync_factor,
            4,
        )
        return rec

    def all_profiles(self) -> Dict[str, Dict[str, Any]]:
        return {op_id: rec.to_dict() for op_id, rec in self._records.items()}
