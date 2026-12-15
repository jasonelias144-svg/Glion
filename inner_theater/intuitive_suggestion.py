"""Immutable non-compelling intuitive suggestion arriving spontaneously from below the surface."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class IntuitiveSuggestion:
    """An unprompted clue or possible next action offered without compulsion.

    `compelling` is always False: the conscious agent is free to follow it as a
    clue, mentally simulate it, defer it, or ignore it completely.
    `rationale_opaque` is always True: the hidden background resonance that
    generated it is not exposed to conscious monologue.
    """

    suggestion_id: str
    suggested_action: str
    clue_label: str
    source_engrams: Tuple[str, ...]
    confidence_feel: float
    focal_points: Tuple[Tuple[float, float, float], ...] = ()
    compelling: bool = False
    rationale_opaque: bool = True
