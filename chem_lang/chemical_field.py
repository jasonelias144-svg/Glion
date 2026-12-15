"""Multi-domain chemical field with release, clearance, Laplacian diffusion, and tonic baseline."""

from __future__ import annotations

from typing import Dict, Iterable, List, Tuple


class ChemicalField:
    """Maintains dimensionless chemical concentrations c_k(t) and tonic baselines across domains."""

    def __init__(
        self,
        domains: Iterable[str],
        taus: Dict[str, float],
        tau_base: float = 25.0,
        epsilon: float = 0.05,
    ) -> None:
        self.domains: List[str] = list(domains)
        self.taus: Dict[str, float] = dict(taus)
        self.tau_base: float = tau_base
        self.epsilon: float = epsilon

        self.c: Dict[str, Dict[str, float]] = {
            chem: {d: 0.0 for d in self.domains} for chem in self.taus
        }
        self.baseline: Dict[str, Dict[str, float]] = {
            chem: {d: 0.0 for d in self.domains} for chem in self.taus
        }
        # Symmetric gap-junction conductances: (domain_a, domain_b) -> kappa
        self.conductances: Dict[Tuple[str, str], float] = {}

    def connect(self, domain_a: str, domain_b: str, kappa: float) -> None:
        if kappa < 0.0:
            raise ValueError("Conductance kappa must be non-negative.")
        if domain_a == domain_b:
            return
        self.conductances[(domain_a, domain_b)] = kappa
        self.conductances[(domain_b, domain_a)] = kappa

    def set_level(self, domain: str, chem: str, value: float, sync_baseline: bool = False) -> None:
        val = max(0.0, value)
        self.c[chem][domain] = val
        if sync_baseline:
            self.baseline[chem][domain] = val

    def get(self, domain: str, chem: str) -> float:
        return self.c[chem][domain]

    def get_baseline(self, domain: str, chem: str) -> float:
        return self.baseline[chem][domain]

    def signed_contrast(self, domain: str, chem: str) -> float:
        """Weber-Fechner relative contrast Delta_k(t) = (c - c_bar) / (c_bar + eps)."""
        c_val = self.c[chem][domain]
        c_bar = self.baseline[chem][domain]
        return (c_val - c_bar) / (c_bar + self.epsilon)

    def max_degree(self) -> float:
        if not self.domains:
            return 0.0
        degrees = {d: 0.0 for d in self.domains}
        for (a, _b), kappa in self.conductances.items():
            if a in degrees:
                degrees[a] += kappa
        return max(degrees.values())

    def check_euler_stability(self, dt: float) -> bool:
        """Returns True iff dt * (1/tau_k + max_degree) < 1 for all chemicals."""
        deg = self.max_degree()
        return all(dt * (1.0 / tau + deg) < 1.0 for tau in self.taus.values())

    def step(
        self,
        releases: Dict[str, Dict[str, float]] | None = None,
        dt: float = 1.0,
    ) -> None:
        """Advance concentrations and slow tonic baselines by dt using explicit Euler."""
        if not self.check_euler_stability(dt):
            raise ValueError("Euler stability condition violated: reduce dt, increase tau, or lower kappa.")
        releases = releases or {}
        next_c: Dict[str, Dict[str, float]] = {chem: {} for chem in self.taus}
        next_base: Dict[str, Dict[str, float]] = {chem: {} for chem in self.taus}

        for chem, tau in self.taus.items():
            for d in self.domains:
                cur = self.c[chem][d]
                sigma = releases.get(d, {}).get(chem, 0.0)
                laplacian = sum(
                    kappa * (cur - self.c[chem][nb])
                    for (src, nb), kappa in self.conductances.items()
                    if src == d
                )
                dc = sigma - (cur / tau) - laplacian
                next_c[chem][d] = max(0.0, cur + dt * dc)

                base = self.baseline[chem][d]
                dbase = (cur - base) / self.tau_base
                next_base[chem][d] = max(0.0, base + dt * dbase)

        self.c = next_c
        self.baseline = next_base
