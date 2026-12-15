"""Adapter wrapping modular_ai's ClassifierRouter with NE/ADO syntax and DA-gated updates."""

from __future__ import annotations

import math
from typing import Any, Dict, Tuple

from chem_lang.chemical_field import ChemicalField
from chem_lang.coincidence_gate import CoincidenceGate
from chem_lang.lexicon import CoreLexicon
from chem_lang.operators import ModulationAlgebra
from chem_lang.receptor import Receptor


class ChemicalRouterAdapter:
    """Modulates specialist routing scores and SGD learning rate without changing RouterDecision."""

    def __init__(
        self,
        router: Any,
        field: ChemicalField,
        domain: str,
        base_threshold: float = 0.45,
        receptors: Dict[str, Receptor] | None = None,
    ) -> None:
        self.router = router
        self.field = field
        self.domain = domain
        self.base_threshold = base_threshold
        self.receptors: Dict[str, Receptor] = receptors or CoreLexicon.default_receptors()
        self.gates: Dict[str, CoincidenceGate] = {}
        self.last_mode: str = "precision_sharpen"

    def route_scores(self, raw_scores: Dict[str, float], dt: float = 1.0) -> Tuple[str, Dict[str, float]]:
        """Apply NE non-commutative syntax and A1 lateral shunting to candidate specialist scores."""
        ne_c, ne_b = self.field.get(self.domain, "NE"), self.field.get_baseline(self.domain, "NE")
        ado_c, ado_b = self.field.get(self.domain, "ADO"), self.field.get_baseline(self.domain, "ADO")

        r_a2 = self.receptors["alpha2"].step(ne_c, ne_b, dt)
        r_a1 = self.receptors["alpha1"].step(ne_c, ne_b, dt)
        r_a1_ado = self.receptors["A1"].step(ado_c, ado_b, dt)

        gain_g = math.exp(0.6 * r_a2 + 0.8 * r_a1)
        theta = self.base_threshold

        # Step 1: NE-driven non-commutative transform
        transformed: Dict[str, float] = {}
        if r_a1 > 0.35:
            self.last_mode = "sensitivity_rescue"
            for name, score in raw_scores.items():
                transformed[name] = ModulationAlgebra.sensitivity_rescue(score, gain_g, theta)
        else:
            self.last_mode = "precision_sharpen"
            for name, score in raw_scores.items():
                transformed[name] = ModulationAlgebra.precision_sharpen(score, gain_g, theta)

        # Step 2: A1 adenosine lateral shunting across peers
        modulated: Dict[str, float] = {}
        for name, score in transformed.items():
            peers = [v for k, v in transformed.items() if k != name]
            modulated[name] = ModulationAlgebra.lateral_suppress(score, peers, lam=0.6 * r_a1_ado)

        winner = max(modulated, key=lambda k: modulated[k])
        for name, score in modulated.items():
            gate = self.gates.setdefault(name, CoincidenceGate())
            gate.update_trace(fired=(name == winner and score > 0.0), dt=dt)

        return winner, modulated

    def apply_feedback(self, specialist_name: str, base_lr: float = 0.10, dt: float = 1.0) -> float:
        """Compute signed, coincidence-gated learning step for ClassifierRouter's SGD update."""
        gate = self.gates.setdefault(specialist_name, CoincidenceGate())
        da_c, da_b = self.field.get(self.domain, "DA"), self.field.get_baseline(self.domain, "DA")
        r_d1 = self.receptors["D1"].step(da_c, da_b, dt)
        r_d2 = self.receptors["D2"].sense(da_c, da_b)
        contrast = self.field.signed_contrast(self.domain, "DA")
        co_signal = r_d1 if contrast >= 0.0 else r_d2

        effective_delta = gate.signed_plasticity_step(
            weight=0.0,
            proposed_delta=1.0,
            base_eta=base_lr,
            co_agonist_signal=co_signal,
            signed_contrast=contrast,
        )
        if hasattr(self.router, "update_weight") and effective_delta != 0.0:
            self.router.update_weight(specialist_name, effective_delta)
        return effective_delta
