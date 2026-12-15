"""Probationary specialist candidate tracked in shadow-routing mode until maturation or apoptosis."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Tuple


@dataclass
class ProbationaryCandidate:
    """Evaluates shadow performance via trophic fitness V_t and decides MATURE vs APOPTOSIS."""

    candidate_id: str
    domain: str
    fn: Callable[[str], Tuple[str, float]]
    trophic_score: float = 0.50
    age: int = 0
    min_age: int = 3
    max_age: int = 6
    mature_threshold: float = 0.72
    apoptosis_threshold: float = 0.32
    ema_lambda: float = 0.35

    def shadow_eval(self, query: str, shadow_correct: bool, da_contrast: float = 0.0) -> str:
        """Run shadow inference, update trophic survival score V_t, and return lifecycle status."""
        _payload, _score = self.fn(query)
        self.age += 1
        reward = 1.0 if shadow_correct else 0.0
        # Positive DA contrast boosts trophic support; negative contrast accelerates apoptosis
        mod_reward = min(1.0, max(0.0, reward * (1.0 + 0.25 * da_contrast)))
        self.trophic_score = (1.0 - self.ema_lambda) * self.trophic_score + self.ema_lambda * mod_reward
        return self.status()

    def status(self) -> str:
        if self.trophic_score < self.apoptosis_threshold:
            return "APOPTOSIS"
        if self.age >= self.min_age and self.trophic_score >= self.mature_threshold:
            return "MATURE"
        if self.age >= self.max_age:
            return "APOPTOSIS"
        return "PROBATION"
