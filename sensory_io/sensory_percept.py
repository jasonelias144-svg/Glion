"""Unified SensoryPercept representation and SensoryCortex protocol for Glion's multi-modal senses."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Protocol, Tuple


@dataclass(frozen=True)
class SensoryPercept:
    """Unified cortical output emitted by any Glion sensory cortex."""

    modality: str  # visual | auditory | chat_text | file_text | numerical | proprioceptive | fallback_general
    cues: Tuple[str, ...]
    features: Dict[str, float]
    salience: float  # [0.0, 1.0] bottom-up attentional capture
    focal_points: Tuple[Tuple[float, float, float], ...]  # (norm_x, norm_y, polarity) for FractalCanvas
    summary: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class SensoryCortexProtocol(Protocol):
    """Interface implemented by every modality-specific Glion sensory cortex."""

    modality: str

    def can_handle(self, raw_input: Any, modality_hint: str | None = None) -> bool:
        ...

    def process(self, raw_input: Any) -> SensoryPercept:
        ...
