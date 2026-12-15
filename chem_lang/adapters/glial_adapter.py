"""Adapter wrapping GlialMemorySystem with ACh recall gating, DA promotion, and A2A pruning."""

from __future__ import annotations

from typing import Any, Dict

from chem_lang.chemical_field import ChemicalField
from chem_lang.coincidence_gate import CoincidenceGate
from chem_lang.lexicon import CoreLexicon
from chem_lang.receptor import Receptor


class ChemicalGlialAdapter:
    """Connects ChemicalField signals to recall min_confidence, memory promotion, and pruning."""

    def __init__(
        self,
        glial_memory: Any,
        field: ChemicalField,
        domain: str,
        base_min_confidence: float = 0.55,
        receptors: Dict[str, Receptor] | None = None,
    ) -> None:
        self.glial_memory = glial_memory
        self.field = field
        self.domain = domain
        self.base_min_confidence = base_min_confidence
        self.receptors: Dict[str, Receptor] = receptors or CoreLexicon.default_receptors()
        self.gate = CoincidenceGate()

    def effective_min_confidence(self, dt: float = 1.0) -> float:
        """Raise recall confidence bar under M2 ACh to dampen stale priors in novel contexts."""
        ach_c, ach_b = self.field.get(self.domain, "ACh"), self.field.get_baseline(self.domain, "ACh")
        r_m2 = self.receptors["M2"].step(ach_c, ach_b, dt)
        return min(0.98, self.base_min_confidence + 0.30 * r_m2)

    def recall(self, query: str, dt: float = 1.0) -> Any:
        min_conf = self.effective_min_confidence(dt)
        results = self.glial_memory.recall(query, domain=self.domain, min_confidence=min_conf)
        self.gate.update_trace(fired=bool(results), dt=dt)
        return results

    def maybe_promote(self, fact: Any, dt: float = 1.0) -> bool:
        """Promote WorkingMemory fact only when active eligibility coincides with positive DA."""
        da_c, da_b = self.field.get(self.domain, "DA"), self.field.get_baseline(self.domain, "DA")
        r_d1 = self.receptors["D1"].step(da_c, da_b, dt)
        contrast = self.field.signed_contrast(self.domain, "DA")
        if contrast > 0.0 and self.gate.gate_value(r_d1) > 0.25:
            self.glial_memory.promote(fact, domain=self.domain)
            return True
        return False

    def should_prune(self, dt: float = 1.0) -> bool:
        """Trigger viticulture/bonsai compaction when low-affinity A2A adenosine signals fatigue."""
        ado_c, ado_b = self.field.get(self.domain, "ADO"), self.field.get_baseline(self.domain, "ADO")
        r_a2a = self.receptors["A2A"].step(ado_c, ado_b, dt)
        return r_a2a > 0.45
