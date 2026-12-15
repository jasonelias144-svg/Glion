"""Scale-invariant Order-1 FractalNode wrapping any Order1ModelProtocol with chemical emission & hierarchical credit."""

from __future__ import annotations

from typing import Callable, Dict, Iterable, Tuple, Union

from chem_lang import ChemicalField, ModulatedSpecialist
from fractal_chem.hierarchical_credit import HierarchicalEligibility
from fractal_chem.model_adapters import CallableModelAdapter
from fractal_chem.order1_interface import Order1ModelProtocol


class FractalNode:
    """Order-1 atomic unit implementing the universal (X, c^(n+1)) -> (Y, score, sigma) contract."""

    def __init__(
        self,
        name: str,
        domain: str,
        fn: Union[Order1ModelProtocol, Callable[[str], Tuple[str, float]]],
        base_threshold: float = 0.50,
    ) -> None:
        self.name = name
        self.domain = domain
        self.order: int = 1
        self.model: Order1ModelProtocol = fn if isinstance(fn, Order1ModelProtocol) else CallableModelAdapter(fn)
        self.specialist = ModulatedSpecialist(
            name=name,
            domain=domain,
            fn=self._invoke_model,
            base_threshold=base_threshold,
        )
        self.credit = HierarchicalEligibility(order=1)

    def _invoke_model(self, prompt: str) -> Tuple[str, float]:
        out = self.model.infer(prompt)
        return out.payload, out.confidence

    def __call__(
        self,
        x: str,
        parent_field: ChemicalField | None = None,
        parent_domain: str | None = None,
        peer_activations: Iterable[float] = (),
        dt: float = 1.0,
    ) -> Tuple[str, float, Dict[str, float]]:
        """Execute Order-1 model and emit DA/NE/ACh plus tier-scaled metabolic ADO into parent bath."""
        if parent_field is None:
            payload, raw_score = self._invoke_model(x)
            score = max(0.0, raw_score)
        else:
            self.specialist.domain = parent_domain or self.domain
            payload, score = self.specialist(x, parent_field, peer_activations=peer_activations, dt=dt)

        releases: Dict[str, float] = {"ADO": max(0.05, self.model.capability.metabolic_cost)}
        if score >= 0.40:
            releases["DA"] = 0.70
        else:
            releases["NE"] = 1.05
            releases["ACh"] = 0.90
        return payload, score, releases

    def record_causal_share(self, share: float, dt: float = 1.0) -> float:
        return self.credit.update(share, dt=dt)

    def propagate_credit(
        self,
        parent_eligibility: float,
        da_signal: float,
        da_contrast: float,
        base_eta: float = 0.50,
        proposed_delta: float = 0.25,
    ) -> Dict[str, float]:
        """Apply multiplicative three-factor credit to this Order-1 leaf's memory_weight."""
        path_elig = self.credit.chain_gate(parent_eligibility)
        delta = self.credit.compute_weight_delta(
            path_eligibility=path_elig,
            da_signal=da_signal,
            da_contrast=da_contrast,
            base_eta=base_eta,
            proposed_delta=proposed_delta,
        )
        self.specialist.memory_weight += delta
        return {self.name: delta}
