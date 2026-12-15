"""Closed-loop RGP competence ODE driven by ChemicalField and UnifiedGlialMemorySystem."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Tuple

from chem_lang import ChemicalField, CoreLexicon, Receptor
from unified_glial import UnifiedGlialMemorySystem


@dataclass
class RGPCompetence:
    """Integrates dE/dt = alpha*U*(1-E) - beta*D*E - gamma*E from live chemical & glial state."""

    domain: str
    memory_type: str = "factual"
    alpha: float = 0.55
    beta: float = 0.65
    gamma: float = 0.08
    spawn_threshold: float = 0.60
    fact_capacity: int = 10
    competence: float = 0.20
    receptors: Dict[str, Receptor] = field(default_factory=CoreLexicon.default_receptors)

    def __post_init__(self) -> None:
        # Developmental progenitor pathways integrate sustained demand slower than synaptic GPCRs
        for rec in self.receptors.values():
            rec.k_des = 0.15

    def measure_demand_and_debt(
        self,
        chem_field: ChemicalField,
        glial_memory: UnifiedGlialMemorySystem,
        dt: float = 1.0,
    ) -> Tuple[float, float]:
        """Compute unmet demand U_t (NE/ACh/suppression) and maintenance debt D_t (ADO/fact load)."""
        ne_c, ne_b = chem_field.get(self.domain, "NE"), chem_field.get_baseline(self.domain, "NE")
        ach_c, ach_b = chem_field.get(self.domain, "ACh"), chem_field.get_baseline(self.domain, "ACh")
        ado_c, ado_b = chem_field.get(self.domain, "ADO"), chem_field.get_baseline(self.domain, "ADO")

        r_a1 = self.receptors["alpha1"].step(ne_c, ne_b, dt)
        r_nac = self.receptors["nAChR"].step(ach_c, ach_b, dt)
        r_a2a = self.receptors["A2A"].step(ado_c, ado_b, dt)

        suppressed = 1.0 if not glial_memory.should_consult(self.domain, self.memory_type) else 0.0
        demand_u = min(1.0, 0.55 * r_a1 + 0.35 * r_nac + 0.40 * suppressed)

        domain_facts = sum(1 for f in glial_memory.facts.values() if f.domain == self.domain)
        mem_load = min(1.0, domain_facts / max(1, self.fact_capacity))
        debt_d = min(1.0, 0.70 * r_a2a + 0.30 * mem_load)
        return demand_u, debt_d

    def step(
        self,
        chem_field: ChemicalField,
        glial_memory: UnifiedGlialMemorySystem,
        dt: float = 1.0,
    ) -> Tuple[float, float, float]:
        """Advance RGP competence E_t by dt; return (competence, demand_u, debt_d)."""
        demand_u, debt_d = self.measure_demand_and_debt(chem_field, glial_memory, dt)
        de = (
            self.alpha * demand_u * (1.0 - self.competence)
            - self.beta * debt_d * self.competence
            - self.gamma * self.competence
        )
        self.competence = min(1.0, max(0.0, self.competence + dt * de))
        return self.competence, demand_u, debt_d

    def should_spawn(self) -> bool:
        return self.competence >= self.spawn_threshold
