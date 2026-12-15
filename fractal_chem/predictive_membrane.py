"""PredictiveHomeostaticMembrane extending SOC self-tuning with top-down expectation residuals."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict

from chem_lang import ChemicalField
from fractal_chem.homeostatic_membrane import HomeostaticMembrane


@dataclass
class PredictiveHomeostaticMembrane(HomeostaticMembrane):
    """Transmits only unexplained surprise |c - c_hat| upward while adapting thresholds homeostatically."""

    expectation_alpha: float = 0.25
    expectations: Dict[str, float] = field(default_factory=dict)

    def coarse_grain_upward(self, internal_field: ChemicalField) -> Dict[str, float]:
        """Compute upward spillover from surprise residual |c_mean - c_hat|, then update c_hat and SOC bounds."""
        spills: Dict[str, float] = {}
        n_dom = max(1, len(internal_field.domains))

        for chem in internal_field.taus:
            mean_c = sum(internal_field.c[chem].values()) / n_dom
            c_hat = self.expectations.get(chem, mean_c)
            surprise = abs(mean_c - c_hat)

            theta = self.upward_threshold.get(chem, 0.50)
            kappa = self.upward_gain.get(chem, 0.75)
            spill = kappa * max(0.0, surprise - theta)
            spills[chem] = spill

            # Update top-down expectation via EMA
            self.expectations[chem] = (1.0 - self.expectation_alpha) * c_hat + self.expectation_alpha * mean_c

            # SOC homeostatic adaptation toward target_breach_rate
            breached = 1.0 if spill > 0.0 else 0.0
            prev_b = self.breach_rates.get(chem, self.target_breach_rate)
            new_b = (1.0 - self.ema_alpha) * prev_b + self.ema_alpha * breached
            self.breach_rates[chem] = new_b

            err = new_b - self.target_breach_rate
            lo_t, hi_t = self.theta_bounds
            lo_k, hi_k = self.kappa_bounds
            self.upward_threshold[chem] = min(hi_t, max(lo_t, theta + self.eta_theta * err))
            self.upward_gain[chem] = min(hi_k, max(lo_k, kappa * math.exp(-self.eta_kappa * err)))

        return spills

    def snapshot(self) -> Dict[str, Any]:
        """Serialize membrane adaptive state for deterministic checkpoint/restore."""
        return {
            "upward_threshold": dict(self.upward_threshold),
            "upward_gain": dict(self.upward_gain),
            "breach_rates": dict(self.breach_rates),
            "expectations": dict(self.expectations),
        }

    def restore(self, state: Dict[str, Any]) -> None:
        """Restore membrane adaptive state from a snapshot dict."""
        self.upward_threshold = dict(state["upward_threshold"])
        self.upward_gain = dict(state["upward_gain"])
        self.breach_rates = dict(state["breach_rates"])
        self.expectations = dict(state["expectations"])
