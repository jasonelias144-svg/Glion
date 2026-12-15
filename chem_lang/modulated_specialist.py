"""Black-box specialist wrapper modulated by an ambient ChemicalField."""

from __future__ import annotations

import math
from typing import Callable, Dict, Iterable, Tuple

from chem_lang.chemical_field import ChemicalField
from chem_lang.coincidence_gate import CoincidenceGate
from chem_lang.lexicon import CoreLexicon
from chem_lang.operators import ModulationAlgebra
from chem_lang.receptor import Receptor


class ModulatedSpecialist:
    """Wraps f_i: X -> (Y, score) so ambient chemistry modulates execution and memory."""

    def __init__(
        self,
        name: str,
        domain: str,
        fn: Callable[[str], Tuple[str, float]],
        base_threshold: float = 0.50,
        receptors: Dict[str, Receptor] | None = None,
    ) -> None:
        self.name = name
        self.domain = domain
        self.fn = fn
        self.base_threshold = base_threshold
        self.receptors: Dict[str, Receptor] = receptors or CoreLexicon.default_receptors()
        self.gate = CoincidenceGate()
        self.memory_weight: float = 1.0
        self.last_mode: str = "precision_sharpen"

    def __call__(
        self,
        x: str,
        field: ChemicalField,
        peer_activations: Iterable[float] = (),
        dt: float = 1.0,
    ) -> Tuple[str, float]:
        """Preserves X -> (Y, score) outer signature while applying receptor-compiled syntax."""
        payload, raw_score = self.fn(x)

        ne_c, ne_b = field.get(self.domain, "NE"), field.get_baseline(self.domain, "NE")
        da_c, da_b = field.get(self.domain, "DA"), field.get_baseline(self.domain, "DA")
        ach_c, ach_b = field.get(self.domain, "ACh"), field.get_baseline(self.domain, "ACh")
        ado_c, ado_b = field.get(self.domain, "ADO"), field.get_baseline(self.domain, "ADO")

        r_a2 = self.receptors["alpha2"].step(ne_c, ne_b, dt)
        r_a1 = self.receptors["alpha1"].step(ne_c, ne_b, dt)
        r_d2 = self.receptors["D2"].step(da_c, da_b, dt)
        r_nac = self.receptors["nAChR"].step(ach_c, ach_b, dt)
        r_a1_ado = self.receptors["A1"].step(ado_c, ado_b, dt)

        # Compile parameters from receptor pools
        gain_g = math.exp(0.6 * r_a2 + 0.8 * r_a1 + 0.5 * r_nac)
        theta = self.base_threshold + 0.20 * r_d2

        # Non-commutative NE syntax switch: alpha1 burst flips Gamma o Theta -> Theta o Gamma
        if r_a1 > 0.35:
            self.last_mode = "sensitivity_rescue"
            scored = ModulationAlgebra.sensitivity_rescue(raw_score, gain_g, theta)
        else:
            self.last_mode = "precision_sharpen"
            scored = ModulationAlgebra.precision_sharpen(raw_score, gain_g, theta)

        # Apply A1 adenosine lateral shunting
        final_score = ModulationAlgebra.lateral_suppress(scored, peer_activations, lam=0.8 * r_a1_ado)

        # Update fast-wire eligibility trace for coincidence gating
        self.gate.update_trace(fired=(final_score > 0.0), dt=dt)
        return payload, final_score

    def consolidate(
        self,
        field: ChemicalField,
        proposed_delta: float = 0.25,
        base_eta: float = 0.50,
        dt: float = 1.0,
    ) -> float:
        """Commit signed plasticity update iff fast wire eligibility and DA signal coincide."""
        da_c = field.get(self.domain, "DA")
        da_b = field.get_baseline(self.domain, "DA")
        # High-affinity D2 senses tonic presence; D1 senses phasic bursts
        r_d1 = self.receptors["D1"].step(da_c, da_b, dt)
        r_d2 = self.receptors["D2"].sense(da_c, da_b)
        contrast = field.signed_contrast(self.domain, "DA")
        co_signal = r_d1 if contrast >= 0.0 else r_d2

        self.memory_weight = self.gate.signed_plasticity_step(
            weight=self.memory_weight,
            proposed_delta=proposed_delta,
            base_eta=base_eta,
            co_agonist_signal=co_signal,
            signed_contrast=contrast,
        )
        return self.memory_weight
