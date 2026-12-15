"""Neurogenic niche managing RGP spawning, shadow probation, graduation, and apoptosis."""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Tuple

from chem_lang import ChemicalField, ModulatedSpecialist
from neurogenesis.probationary_candidate import ProbationaryCandidate
from neurogenesis.rgp_competence import RGPCompetence
from unified_glial import UnifiedGlialMemorySystem


class NeurogenicNiche:
    """Connects RGPCompetence to a live specialist registry with bounded probationary slots."""

    def __init__(
        self,
        domain: str,
        chem_field: ChemicalField,
        glial_memory: UnifiedGlialMemorySystem,
        rgp: RGPCompetence | None = None,
        max_probation_slots: int = 2,
    ) -> None:
        self.domain = domain
        self.chem_field = chem_field
        self.glial_memory = glial_memory
        self.rgp = rgp or RGPCompetence(domain=domain)
        self.max_probation_slots = max_probation_slots

        self.probationary: Dict[str, ProbationaryCandidate] = {}
        self.live_registry: Dict[str, ModulatedSpecialist] = {}
        self.reaped_ids: List[str] = []
        self._spawn_counter: int = 0

    def tick_and_maybe_spawn(
        self,
        factory: Callable[[str], Callable[[str], Tuple[str, float]]],
        dt: float = 1.0,
    ) -> Optional[ProbationaryCandidate]:
        """Step RGP competence ODE and spawn into probationary niche if threshold cleared."""
        self.rgp.step(self.chem_field, self.glial_memory, dt=dt)
        if not self.rgp.should_spawn():
            return None
        if len(self.probationary) >= self.max_probation_slots:
            return None

        self._spawn_counter += 1
        cid = f"{self.domain}_spec_{self._spawn_counter}"
        candidate = ProbationaryCandidate(candidate_id=cid, domain=self.domain, fn=factory(cid))
        self.probationary[cid] = candidate
        # Asymmetric division consumes part of the RGP competence pool
        self.rgp.competence *= 0.55
        return candidate

    def evaluate_shadow(self, query: str, outcomes: Dict[str, bool]) -> Dict[str, str]:
        """Shadow-evaluate active candidates, graduating winners and reaping failures."""
        da_contrast = self.chem_field.signed_contrast(self.domain, "DA")
        transitions: Dict[str, str] = {}

        for cid in list(self.probationary.keys()):
            cand = self.probationary[cid]
            correct = outcomes.get(cid, False)
            state = cand.shadow_eval(query, shadow_correct=correct, da_contrast=da_contrast)
            transitions[cid] = state

            if state == "MATURE":
                self.live_registry[cid] = ModulatedSpecialist(cid, self.domain, cand.fn)
                del self.probationary[cid]
                self.chem_field.step(releases={self.domain: {"DA": 0.60}}, dt=1.0)
            elif state == "APOPTOSIS":
                del self.probationary[cid]
                self.reaped_ids.append(cid)
                self.chem_field.step(releases={self.domain: {"ADO": 0.20}}, dt=1.0)

        return transitions
