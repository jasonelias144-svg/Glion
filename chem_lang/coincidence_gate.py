"""Coincidence gating [G] |> Pi combining fast wire eligibility traces with slow bath signals."""

from __future__ import annotations

import math


class CoincidenceGate:
    """Tracks eligibility trace e_i(t) and computes multiplicative gate G_i = e_i * rho_co."""

    def __init__(self, tau_e: float = 3.0, beta_contrast: float = 1.5) -> None:
        self.tau_e: float = tau_e
        self.beta_contrast: float = beta_contrast
        self.eligibility: float = 0.0

    def update_trace(self, fired: bool, dt: float = 1.0) -> float:
        indicator = 1.0 if fired else 0.0
        de = -(self.eligibility / self.tau_e) + indicator * (1.0 - self.eligibility)
        self.eligibility = min(1.0, max(0.0, self.eligibility + dt * de))
        return self.eligibility

    def gate_value(self, co_agonist_signal: float) -> float:
        return self.eligibility * max(0.0, co_agonist_signal)

    def signed_plasticity_step(
        self,
        weight: float,
        proposed_delta: float,
        base_eta: float,
        co_agonist_signal: float,
        signed_contrast: float,
    ) -> float:
        """Apply [G_i] |> Pi_eta with Weber-Fechner sign (reinforce on burst, depress on dip)."""
        g_val = self.gate_value(co_agonist_signal)
        direction = math.tanh(self.beta_contrast * signed_contrast)
        return weight + (g_val * base_eta * direction) * proposed_delta
