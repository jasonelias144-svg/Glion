"""World Interface: contract for simulation environments inhabited by Models, Avatars, and Model-Avatars."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Protocol, Sequence, Tuple


@dataclass(frozen=True)
class WorldStatePacket:
    """Sensory and contextual snapshot emitted by a simulation World on each step."""

    world_id: str
    tick: int
    sensory_inputs: Tuple[Any, ...]
    available_actions: Tuple[str, ...]
    observation: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class WorldActionResult:
    """Consequence of executing an exterior action inside a simulation World."""

    world_id: str
    tick: int
    action_id: str
    success: bool
    reward: float
    hazard_triggered: bool
    detail: str


class WorldProtocol(Protocol):
    """Interface implemented by any simulation World that a Glion Model-Avatar can inhabit."""

    world_id: str

    def observe(self) -> WorldStatePacket:
        ...

    def apply_action(
        self,
        action_id: str,
        operator_present: bool = False,
        suit_amplified: bool = False,
    ) -> WorldActionResult:
        ...
