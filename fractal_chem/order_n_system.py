"""Recursive Order-n system exposing the exact same interface as Order-1 FractalNode."""

from __future__ import annotations

from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

from chem_lang import ChemicalField, CoreLexicon
from fractal_chem.glial_membrane import GlialMembrane
from fractal_chem.hierarchical_credit import HierarchicalEligibility
from neurogenesis import NeurogenicNiche, ProbationaryCandidate, RGPCompetence
from unified_glial import UnifiedGlialMemorySystem


class OrderNSystem:
    """Order-n modular system with internal ChemicalField (tau*r^(n-1)), GlialMembrane, RGP niche, and hierarchical credit."""

    def __init__(
        self,
        name: str,
        order: int,
        children: Dict[str, Any],
        scale_ratio: float = 3.0,
        membrane: GlialMembrane | None = None,
        enable_neurogenesis: bool = False,
    ) -> None:
        if order < 2:
            raise ValueError("OrderNSystem requires order >= 2 (use FractalNode for order 1).")
        self.name = name
        self.order = order
        self.children: Dict[str, Any] = dict(children)
        self.scale_ratio = scale_ratio

        factor = scale_ratio ** (order - 1)
        scaled_taus = {chem: tau * factor for chem, tau in CoreLexicon.DEFAULT_TAUS.items()}
        self.internal_domain = f"{name}_core"
        self.internal_field = ChemicalField([self.internal_domain], scaled_taus)
        self.glial_memory = UnifiedGlialMemorySystem()
        self.membrane = membrane or GlialMembrane()
        self.credit = HierarchicalEligibility(order=order, scale_ratio=scale_ratio)

        self.niche: Optional[NeurogenicNiche] = None
        if enable_neurogenesis:
            rgp = RGPCompetence(domain=self.internal_domain, spawn_threshold=0.55)
            self.niche = NeurogenicNiche(self.internal_domain, self.internal_field, self.glial_memory, rgp=rgp)
        self._probationary_subsystems: Dict[str, Any] = {}

    def __call__(
        self,
        x: str,
        parent_field: ChemicalField | None = None,
        parent_domain: str | None = None,
        peer_activations: Iterable[float] = (),
        dt: float = 1.0,
    ) -> Tuple[str, float, Dict[str, float]]:
        """Scale-invariant execution: downward bias -> run Order-(n-1) children -> record causal shares -> upward spillover."""
        downward = (
            self.membrane.transduce_downward(parent_field, parent_domain or self.internal_domain, dt=dt)
            if parent_field is not None
            else {}
        )

        outputs: List[Tuple[str, str, float]] = []
        agg_releases: Dict[str, float] = dict(downward)

        for child_name, child in self.children.items():
            payload, score, child_rel = child(
                x,
                parent_field=self.internal_field,
                parent_domain=self.internal_domain,
                peer_activations=(),
                dt=dt,
            )
            outputs.append((child_name, payload, score))
            for chem, val in child_rel.items():
                agg_releases[chem] = agg_releases.get(chem, 0.0) + (val / max(1, len(self.children)))

        self.internal_field.step(releases={self.internal_domain: agg_releases}, dt=dt)
        macro_releases = self.membrane.coarse_grain_upward(self.internal_field)

        best_name, best_payload, best_score = max(outputs, key=lambda item: item[2])
        # Update each child's causal share (winner-take-all attribution)
        for child_name, child in self.children.items():
            if hasattr(child, "record_causal_share"):
                share = 1.0 if (child_name == best_name and best_score > 0.0) else 0.0
                child.record_causal_share(share, dt=dt)

        # If this OrderNSystem is the top-level root (no parent), mark its own trace active when it produced output
        if parent_field is None:
            self.record_causal_share(1.0 if best_score > 0.0 else 0.0, dt=dt)

        return f"[{self.name}->{best_name}] {best_payload}", best_score, macro_releases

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
        """Multiply own eligibility into path_elig and cascade credit down to all Order-(n-1) children."""
        path_elig = self.credit.chain_gate(parent_eligibility)
        deltas: Dict[str, float] = {}
        for child in self.children.values():
            if hasattr(child, "propagate_credit"):
                deltas.update(
                    child.propagate_credit(
                        parent_eligibility=path_elig,
                        da_signal=da_signal,
                        da_contrast=da_contrast,
                        base_eta=base_eta,
                        proposed_delta=proposed_delta,
                    )
                )
        return deltas

    def deliver_macro_reward(
        self,
        da_level: float,
        base_eta: float = 0.50,
        proposed_delta: float = 0.25,
        dt: float = 1.0,
    ) -> Dict[str, float]:
        """Inject a macro DA outcome at this root and cascade signed three-factor credit to all leaves."""
        self.internal_field.set_level(self.internal_domain, "DA", da_level)
        da_c = self.internal_field.get(self.internal_domain, "DA")
        da_b = self.internal_field.get_baseline(self.internal_domain, "DA")
        contrast = self.internal_field.signed_contrast(self.internal_domain, "DA")
        recs = self.membrane.outer_receptors
        da_signal = recs["D1"].step(da_c, da_b, dt) if contrast >= 0.0 else recs["D2"].sense(da_c, da_b)
        return self.propagate_credit(
            parent_eligibility=1.0,
            da_signal=da_signal,
            da_contrast=contrast,
            base_eta=base_eta,
            proposed_delta=proposed_delta,
        )

    def tick_neurogenesis(
        self,
        cluster_factory: Callable[[str], Any],
        dt: float = 1.0,
    ) -> Optional[ProbationaryCandidate]:
        """Spawn a whole Order-(n-1) subsystem into shadow probation when macro demand clears E_spawn."""
        if self.niche is None:
            return None

        def _wrapped_factory(cid: str) -> Callable[[str], Tuple[str, float]]:
            subsystem = cluster_factory(cid)
            self._probationary_subsystems[cid] = subsystem
            return lambda q: subsystem(q, parent_field=self.internal_field, parent_domain=self.internal_domain)[:2]

        return self.niche.tick_and_maybe_spawn(_wrapped_factory, dt=dt)

    def evaluate_shadow_clusters(self, query: str, outcomes: Dict[str, bool]) -> Dict[str, str]:
        """Shadow-evaluate probationary Order-(n-1) clusters; promote MATURE clusters into self.children."""
        if self.niche is None:
            return {}
        transitions = self.niche.evaluate_shadow(query, outcomes)
        for cid, status in transitions.items():
            if status == "MATURE" and cid in self._probationary_subsystems:
                self.children[cid] = self._probationary_subsystems.pop(cid)
            elif status == "APOPTOSIS":
                self._probationary_subsystems.pop(cid, None)
        return transitions
