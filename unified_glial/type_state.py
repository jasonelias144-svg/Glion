"""Per-(domain, memory_type) precision, three-way recall telemetry, and suppression cooldown."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class TypeState:
    """Unifies Branch A TypeState precision/cooldown with Branch B per-domain hit/attempt stats."""

    domain: str
    memory_type: str
    hits: int = 0
    attempts: int = 0
    irrelevant: int = 0
    retractions: int = 0
    suppression_cooldown: int = 0
    min_precision_floor: float = 0.35

    @property
    def precision(self) -> float:
        """Laplace-smoothed precision in [0, 1], penalized by irrelevant and retracted recalls."""
        denom = self.attempts + self.irrelevant + 2 * self.retractions + 2
        return (self.hits + 1) / denom

    @property
    def is_suppressed(self) -> bool:
        return self.suppression_cooldown > 0

    def record_outcome(
        self,
        helpful: int = 0,
        misses: int = 0,
        irrelevant: int = 0,
        retracted: int = 0,
        cooldown_turns: int = 3,
    ) -> None:
        self.hits += max(0, helpful)
        self.attempts += max(0, helpful + misses)
        self.irrelevant += max(0, irrelevant)
        self.retractions += max(0, retracted)
        if retracted > 0 or (self.attempts >= 3 and self.precision < self.min_precision_floor):
            self.suppression_cooldown = max(self.suppression_cooldown, cooldown_turns)

    def tick(self) -> None:
        if self.suppression_cooldown > 0:
            self.suppression_cooldown -= 1
