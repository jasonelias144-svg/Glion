"""Self-tuning HomeostaticMembrane that locks Order-n boundaries inside the critical band."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict

from chem_lang import ChemicalField
from fractal_chem.glial_membrane import GlialMembrane


@dataclass
class HomeostaticMembrane(GlialMembrane):
    """Extends GlialMembrane with SOC negative-feedback adaptation on theta_mem and kappa_up."""

    target_breach_rate: float = 0.25
    ema_alpha: float = 0.20
    eta_theta: float = 0.08
    eta_kappa: float = 0.12
    theta_bounds: tuple[float, float] = (0.15, 1.40)
    kappa_bounds: tuple[float, float] = (0.20, 1.50)
    breach_rates: Dict[str, float] = field(default_factory=dict)

    def coarse_grain_upward(self, internal_field: ChemicalField) -> Dict[str, float]:
        """Compute upward spillover, then adapt threshold and gain toward target_breach_rate."""
        spills = super().coarse_grain_upward(internal_field)

        for chem in internal_field.taus:
            breached = 1.0 if spills.get(chem, 0.0) > 0.0 else 0.0
            prev_b = self.breach_rates.get(chem, self.target_breach_rate)
            new_b = (1.0 - self.ema_alpha) * prev_b + self.ema_alpha * breached
            self.breach_rates[chem] = new_b

            err = new_b - self.target_breach_rate
            cur_theta = self.upward_threshold.get(chem, 0.50)
            cur_kappa = self.upward_gain.get(chem, 0.75)

            lo_t, hi_t = self.theta_bounds
            lo_k, hi_k = self.kappa_bounds
            self.upward_threshold[chem] = min(hi_t, max(lo_t, cur_theta + self.eta_theta * err))
            self.upward_gain[chem] = min(hi_k, max(lo_k, cur_kappa * math.exp(-self.eta_kappa * err)))

        return spills
