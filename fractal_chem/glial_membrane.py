"""Semi-permeable GlialMembrane performing upward coarse-graining and downward top-down bias."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict

from chem_lang import ChemicalField, CoreLexicon, Receptor


@dataclass
class GlialMembrane:
    """Renormalizes chemistry across adjacent fractal orders (n <-> n+1)."""

    upward_gain: Dict[str, float] = field(
        default_factory=lambda: {"DA": 0.80, "NE": 0.90, "ACh": 0.85, "5HT": 0.50, "ADO": 0.75}
    )
    upward_threshold: Dict[str, float] = field(
        default_factory=lambda: {"DA": 0.45, "NE": 0.50, "ACh": 0.45, "5HT": 0.40, "ADO": 0.55}
    )
    downward_gain: Dict[str, float] = field(
        default_factory=lambda: {"DA": 0.20, "NE": 0.25, "ACh": 0.25, "5HT": 0.20, "ADO": 0.20}
    )
    outer_receptors: Dict[str, Receptor] = field(default_factory=CoreLexicon.default_receptors)

    def coarse_grain_upward(self, internal_field: ChemicalField) -> Dict[str, float]:
        """Emit macro release sigma^(n->n+1) only when mean internal concentration breaches threshold."""
        macro_releases: Dict[str, float] = {}
        n_domains = max(1, len(internal_field.domains))
        for chem in internal_field.taus:
            mean_c = sum(internal_field.get(d, chem) for d in internal_field.domains) / n_domains
            theta = self.upward_threshold.get(chem, 0.50)
            kappa_up = self.upward_gain.get(chem, 0.50)
            spill = kappa_up * max(0.0, mean_c - theta)
            if spill > 0.0:
                macro_releases[chem] = spill
        return macro_releases

    def transduce_downward(
        self,
        parent_field: ChemicalField,
        parent_domain: str,
        dt: float = 1.0,
    ) -> Dict[str, float]:
        """Translate parent macro field into bounded tonic inflow via outer membrane receptors."""
        inflow: Dict[str, float] = {}
        chem_to_outer = {"DA": "D2", "NE": "alpha2", "ACh": "M2", "5HT": "HT1A", "ADO": "A1"}
        for chem, rec_name in chem_to_outer.items():
            if chem not in parent_field.taus:
                continue
            c_val = parent_field.get(parent_domain, chem)
            c_base = parent_field.get_baseline(parent_domain, chem)
            occ = self.outer_receptors[rec_name].step(c_val, c_base, dt)
            inflow[chem] = self.downward_gain.get(chem, 0.20) * occ
        return inflow
