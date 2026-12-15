"""Order-scaled hierarchical eligibility trace for three-factor cross-order credit assignment."""

from __future__ import annotations

import math


class HierarchicalEligibility:
    """Tracks order-scaled eligibility e^(n)(t) and computes multiplicative path credit."""

    def __init__(
        self,
        order: int,
        base_tau_e: float = 3.0,
        scale_ratio: float = 3.0,
        beta_contrast: float = 1.5,
    ) -> None:
        self.order = order
        self.tau_e: float = base_tau_e * (scale_ratio ** max(0, order - 1))
        self.beta_contrast: float = beta_contrast
        self.eligibility: float = 0.0

    def update(self, causal_share: float, dt: float = 1.0) -> float:
        """Advance trace with causal contribution share w_u in [0, 1]."""
        w = min(1.0, max(0.0, causal_share))
        de = -(self.eligibility / self.tau_e) + w * (1.0 - self.eligibility)
        self.eligibility = min(1.0, max(0.0, self.eligibility + dt * de))
        return self.eligibility

    def chain_gate(self, parent_eligibility: float) -> float:
        """Multiplicative path eligibility: prod_{k=n}^N e^(k)."""
        return max(0.0, parent_eligibility) * self.eligibility

    def compute_weight_delta(
        self,
        path_eligibility: float,
        da_signal: float,
        da_contrast: float,
        base_eta: float = 0.50,
        proposed_delta: float = 0.25,
    ) -> float:
        """Compute signed three-factor plasticity update from full ancestor path eligibility."""
        gate = max(0.0, path_eligibility) * max(0.0, da_signal)
        direction = math.tanh(self.beta_contrast * da_contrast)
        return (gate * base_eta * direction) * proposed_delta
