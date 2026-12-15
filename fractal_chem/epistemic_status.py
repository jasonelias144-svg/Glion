"""Terminal epistemic status lattice ensuring higher layers never overwrite lower-order refusals."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class EpistemicStatus(IntEnum):
    """Monotonic severity lattice: higher values dominate lower values across wrapper boundaries."""

    OK = 0
    DEGRADED = 1
    ABSTAIN = 2
    REFUSE = 3
    QUARANTINED = 4


@dataclass(frozen=True)
class EpistemicOutcome:
    """Structured result carrying payload, confidence, and refusal-preserving epistemic status."""

    status: EpistemicStatus
    specialist_id: str
    confidence: float
    reason: str = ""

    @property
    def is_terminal(self) -> bool:
        """True if this outcome represents an epistemic stop that upper layers must preserve."""
        return self.status >= EpistemicStatus.ABSTAIN


def preserve_terminal_status(
    lower: EpistemicOutcome,
    upper: EpistemicOutcome,
) -> EpistemicOutcome:
    """Lattice join: preserve the stricter epistemic status when wrapping lower-order outputs."""
    if lower.status >= upper.status:
        return lower
    return upper
