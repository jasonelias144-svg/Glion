"""Operator Interface: protocol and data contracts for human or AI operators plugging into a Glion Model-Avatar."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Protocol, Tuple


@dataclass(frozen=True)
class OperatorProfile:
    """Identity and role of an external operator (human or AI agent) docking into a Model-Avatar."""

    operator_id: str
    operator_type: str  # "human" | "ai_agent"
    display_name: str
    strategic_bonus: float = 0.25  # High-level insight an operator contributes when amplified


@dataclass(frozen=True)
class SuitHudSnapshot:
    """Heads-Up Display projected by a Glion Model-Avatar to its docked operator."""

    tick: int
    world_id: str
    modalities_active: Tuple[str, ...]
    binding_status: str
    fused_salience: float
    surfaced_memories: Tuple[str, ...]
    intuition_clue: str
    ado_fatigue: float
    canvas_ascii: str
    world_observation: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class OperatorIntent:
    """Action or steering command proposed by a docked operator after viewing the Suit HUD."""

    action_id: str
    confidence: float = 0.80
    rationale: str = ""
    override_safety: bool = False  # Only honored in avatar_direct mode if interlock is off


class OperatorProtocol(Protocol):
    """Interface implemented by any human proxy or AI agent piloting a Glion Model-Avatar."""

    profile: OperatorProfile

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        ...
