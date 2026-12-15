"""Habenular dopamine immune guard preventing wireheading and DA lock-in by hallucinating specialists."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ImmuneVerdict:
    """Result of auditing a specialist's confidence against external verification."""

    specialist_id: str
    hallucination_error: float
    trust_score: float
    effective_da_contrast: float
    quarantined: bool


class DopamineImmuneGuard:
    """Tracks per-specialist credibility and injects habenular DA dips on overconfident hallucinations."""

    def __init__(
        self,
        calibration_slack: float = 0.15,
        penalty_rate: float = 0.45,
        recovery_rate: float = 0.05,
        habenula_gain: float = 1.20,
        quarantine_threshold: float = 0.30,
    ) -> None:
        self.calibration_slack = calibration_slack
        self.penalty_rate = penalty_rate
        self.recovery_rate = recovery_rate
        self.habenula_gain = habenula_gain
        self.quarantine_threshold = quarantine_threshold
        self._trust: Dict[str, float] = {}

    def get_trust(self, specialist_id: str) -> float:
        """Return current credibility score T_u in [0, 1] (default 1.0)."""
        return self._trust.get(specialist_id, 1.0)

    def is_quarantined(self, specialist_id: str) -> bool:
        """True iff specialist trust has fallen below the quarantine threshold."""
        return self.get_trust(specialist_id) < self.quarantine_threshold

    def evaluate(
        self,
        specialist_id: str,
        reported_confidence: float,
        external_verification: float,
        raw_da_contrast: float,
    ) -> ImmuneVerdict:
        """Audit confidence vs. external ground truth and return gated/inverted DA contrast."""
        p = min(1.0, max(0.0, reported_confidence))
        v = min(1.0, max(0.0, external_verification))
        h = max(0.0, p - v - self.calibration_slack)

        trust = self.get_trust(specialist_id)
        trust = trust - (self.penalty_rate * h) + (self.recovery_rate * (1.0 - h) * v)
        trust = min(1.0, max(0.0, trust))
        self._trust[specialist_id] = trust

        if h > 0.0:
            eff_da = -self.habenula_gain * h
        else:
            eff_da = trust * raw_da_contrast

        return ImmuneVerdict(
            specialist_id=specialist_id,
            hallucination_error=h,
            trust_score=trust,
            effective_da_contrast=eff_da,
            quarantined=trust < self.quarantine_threshold,
        )
