"""Adapter wrapping modular_ai's PlanCache with ACh uncertainty bypass and D1 write gating."""

from __future__ import annotations

from typing import Any, Dict, Optional

from chem_lang.chemical_field import ChemicalField
from chem_lang.lexicon import CoreLexicon
from chem_lang.receptor import Receptor


class ChemicalPlanCacheAdapter:
    """Raises cache-hit bar under high ACh/NE and gates new plan writes on D1 dopamine."""

    def __init__(
        self,
        plan_cache: Any,
        field: ChemicalField,
        domain: str,
        base_similarity: float = 0.80,
        receptors: Dict[str, Receptor] | None = None,
    ) -> None:
        self.plan_cache = plan_cache
        self.field = field
        self.domain = domain
        self.base_similarity = base_similarity
        self.receptors: Dict[str, Receptor] = receptors or CoreLexicon.default_receptors()

    def effective_threshold(self, dt: float = 1.0) -> float:
        ach_c, ach_b = self.field.get(self.domain, "ACh"), self.field.get_baseline(self.domain, "ACh")
        ne_c, ne_b = self.field.get(self.domain, "NE"), self.field.get_baseline(self.domain, "NE")
        r_m2 = self.receptors["M2"].step(ach_c, ach_b, dt)
        r_nac = self.receptors["nAChR"].step(ach_c, ach_b, dt)
        r_a1 = self.receptors["alpha1"].step(ne_c, ne_b, dt)
        # High ACh or NE surprise pushes similarity threshold above 1.0 -> clean cache bypass
        return self.base_similarity + 0.15 * r_m2 + 0.30 * r_nac + 0.35 * r_a1

    def get(self, query: str, similarity: float, dt: float = 1.0) -> Optional[Any]:
        """Return cached Plan only if similarity clears the chemically modulated bar."""
        if similarity < self.effective_threshold(dt):
            return None
        return self.plan_cache.get(query)

    def put(self, query: str, plan: Any, dt: float = 1.0) -> bool:
        """Persist a new Plan only when D1 dopamine confirms positive outcome."""
        da_c, da_b = self.field.get(self.domain, "DA"), self.field.get_baseline(self.domain, "DA")
        r_d1 = self.receptors["D1"].step(da_c, da_b, dt)
        if r_d1 < 0.35:
            return False
        self.plan_cache.put(query, plan)
        return True
