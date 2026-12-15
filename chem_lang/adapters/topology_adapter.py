"""Adapter wrapping modular_ai's TriModalTopology with 5-HT/NE mode escalation and outcome emission."""

from __future__ import annotations

from typing import Any, Dict

from chem_lang.chemical_field import ChemicalField
from chem_lang.lexicon import CoreLexicon
from chem_lang.receptor import Receptor


class ChemicalTopologyAdapter:
    """Modulates TriModalTopology dispatch mode and emits chemical feedback from run outcomes."""

    MODES = ("static", "cascade", "planner")

    def __init__(
        self,
        topology: Any,
        field: ChemicalField,
        domain: str,
        receptors: Dict[str, Receptor] | None = None,
    ) -> None:
        self.topology = topology
        self.field = field
        self.domain = domain
        self.receptors: Dict[str, Receptor] = receptors or CoreLexicon.default_receptors()

    def select_mode(self, base_mode: str, dt: float = 1.0) -> str:
        """Escalate dispatch mode under 5-HT patience or NE surprise without altering contracts."""
        ht_c, ht_b = self.field.get(self.domain, "5HT"), self.field.get_baseline(self.domain, "5HT")
        ne_c, ne_b = self.field.get(self.domain, "NE"), self.field.get_baseline(self.domain, "NE")

        r_1a = self.receptors["HT1A"].step(ht_c, ht_b, dt)
        r_2a = self.receptors["HT2A"].step(ht_c, ht_b, dt)
        r_a1 = self.receptors["alpha1"].step(ne_c, ne_b, dt)

        idx = self.MODES.index(base_mode)
        # 5-HT1A suppresses impulsive static drafts; 5-HT2A or NE burst escalates deeper
        if idx == 0 and r_1a > 0.50:
            idx = 1
        if r_2a > 0.45 or r_a1 > 0.35:
            idx = min(2, idx + 1)
        return self.MODES[idx]

    def run(self, request: Any, base_mode: str = "static", dt: float = 1.0) -> Any:
        """Execute wrapped topology in modulated mode, then emit outcome chemicals into field."""
        mode = self.select_mode(base_mode, dt)
        response = self.topology.dispatch(request, mode=mode)
        self.emit_outcome(response, dt=dt)
        return response

    def emit_outcome(self, response: Any, dt: float = 1.0) -> Dict[str, float]:
        """Translate FacadeResponse / trace signals into chemical releases for the domain."""
        releases: Dict[str, float] = {"DA": 0.0, "NE": 0.0, "ACh": 0.0, "5HT": 0.0, "ADO": 0.15}
        succeeded = getattr(response, "succeeded", True)
        draft_abandoned = getattr(response, "draft_abandoned", False)
        steps_used = getattr(response, "steps_used", 1)

        if succeeded and not draft_abandoned:
            releases["DA"] = 0.85
        else:
            releases["NE"] = 1.15
            releases["ACh"] = 0.75

        if steps_used >= 3:
            releases["ADO"] += 0.35
            releases["5HT"] += 0.25

        self.field.step(releases={self.domain: releases}, dt=dt)
        return releases
