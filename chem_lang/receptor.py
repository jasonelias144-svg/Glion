"""Hill-kinetics receptor with allosteric co-transmitters, adaptive Kd shift, and desensitization ODE."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Receptor:
    """Decodes raw concentration into desensitization-adjusted occupancy R(t) * rho(c)."""

    name: str
    chemical: str
    kd_base: float
    hill_n: float
    k_rec: float = 0.20
    k_des: float = 0.60
    gamma_drift: float = 0.0
    surface_fraction: float = 1.0
    # Mapping of co_transmitter_name -> alpha (>0 PAM lowers Kd', <0 NAM raises Kd')
    allosteric_modulators: Dict[str, float] = field(default_factory=dict)

    def effective_kd(
        self,
        tonic_baseline: float = 0.0,
        co_concentrations: Dict[str, float] | None = None,
    ) -> float:
        """Compute Kd' = (Kd_base + gamma * c_bar) modified by allosteric co-transmitters."""
        kd = max(1e-6, self.kd_base + self.gamma_drift * tonic_baseline)
        if not co_concentrations or not self.allosteric_modulators:
            return kd
        for co_chem, alpha in self.allosteric_modulators.items():
            c_co = max(0.0, co_concentrations.get(co_chem, 0.0))
            if c_co == 0.0 or alpha == 0.0:
                continue
            if alpha > 0.0:
                kd = kd / (1.0 + alpha * c_co)
            else:
                kd = kd * (1.0 + abs(alpha) * c_co)
        return max(1e-6, kd)

    def raw_occupancy(
        self,
        concentration: float,
        tonic_baseline: float = 0.0,
        co_concentrations: Dict[str, float] | None = None,
    ) -> float:
        c = max(0.0, concentration)
        if c == 0.0:
            return 0.0
        kd = self.effective_kd(tonic_baseline, co_concentrations)
        c_n = c ** self.hill_n
        return c_n / (kd ** self.hill_n + c_n)

    def sense(
        self,
        concentration: float,
        tonic_baseline: float = 0.0,
        co_concentrations: Dict[str, float] | None = None,
    ) -> float:
        """Return effective receptor signal R(t) * rho(c) without mutating state."""
        return self.surface_fraction * self.raw_occupancy(concentration, tonic_baseline, co_concentrations)

    def step(
        self,
        concentration: float,
        tonic_baseline: float = 0.0,
        dt: float = 1.0,
        co_concentrations: Dict[str, float] | None = None,
    ) -> float:
        """Read current effective signal, then advance receptor desensitization state R(t)."""
        rho = self.raw_occupancy(concentration, tonic_baseline, co_concentrations)
        effective = self.surface_fraction * rho
        dr = self.k_rec * (1.0 - self.surface_fraction) - self.k_des * rho * self.surface_fraction
        self.surface_fraction = min(1.0, max(0.0, self.surface_fraction + dt * dr))
        return effective
