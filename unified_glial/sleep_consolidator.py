"""NREM replay compression and REM cross-domain recombination driven by the 5-chemical lexicon."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Tuple

from chem_lang import ChemicalField, CoreLexicon, Receptor
from unified_glial.glial_memory_system import StoredFact, UnifiedGlialMemorySystem


@dataclass(frozen=True)
class EpisodicTrace:
    """Recorded multi-step execution trace eligible for NREM Sharp-Wave Ripple replay."""

    query: str
    domain: str
    plan_summary: str
    da_gain: float
    steps_used: int


@dataclass(frozen=True)
class SleepReport:
    """Structured telemetry returned after a full NREM -> REM -> Wake consolidation cycle."""

    domain: str
    replayed_plans: List[str]
    pruned_fact_ids: List[str]
    rem_hypotheses_tested: int
    rem_insights_promoted: List[str]
    ado_before: float
    ado_after: float


class SleepConsolidator:
    """Executes A2A-triggered NREM replay/washout and REM gap-junction recombination."""

    def __init__(
        self,
        a2a_threshold: float = 0.45,
        replay_priority_min: float = 0.80,
        washout_fraction: float = 0.70,
        rem_verify_threshold: float = 0.70,
        receptors: Dict[str, Receptor] | None = None,
    ) -> None:
        self.a2a_threshold = a2a_threshold
        self.replay_priority_min = replay_priority_min
        self.washout_fraction = washout_fraction
        self.rem_verify_threshold = rem_verify_threshold
        self.receptors: Dict[str, Receptor] = receptors or CoreLexicon.default_receptors()

    def should_sleep(self, field: ChemicalField, domain: str) -> bool:
        """True iff accumulated Adenosine crosses the low-affinity A2A fatigue threshold."""
        ado_c = field.get(domain, "ADO")
        ado_b = field.get_baseline(domain, "ADO")
        return self.receptors["A2A"].sense(ado_c, ado_b) > self.a2a_threshold

    @staticmethod
    def replay_priority(trace: EpisodicTrace) -> float:
        """P_NREM(T) = da_gain * ln(1 + steps_used)."""
        return max(0.0, trace.da_gain) * math.log1p(max(0, trace.steps_used))

    def run_nrem(
        self,
        field: ChemicalField,
        domain: str,
        glial_memory: UnifiedGlialMemorySystem,
        traces: Iterable[EpisodicTrace],
        plan_cache: Dict[str, str] | None = None,
        receptors_to_restore: Iterable[Receptor] = (),
    ) -> Tuple[List[str], List[str]]:
        """Phase 1 (NREM): Low ACh/NE + High 5-HT/ADO -> compress winning traces, prune, wash out ADO."""
        # Set NREM chemical regime
        field.set_level(domain, "ACh", 0.05)
        field.set_level(domain, "NE", 0.05)
        field.set_level(domain, "5HT", 0.75)

        domain_traces = [t for t in traces if t.domain == domain]
        domain_traces.sort(key=self.replay_priority, reverse=True)

        replayed: List[str] = []
        for tr in domain_traces:
            if self.replay_priority(tr) < self.replay_priority_min:
                continue
            if plan_cache is not None:
                plan_cache[tr.query] = tr.plan_summary
            glial_memory.promote(f"reflex:{tr.query}->{tr.plan_summary}", domain=domain)
            replayed.append(tr.query)

        pruned = glial_memory.prune_domain(domain)

        # Glymphatic washout clears ADO and resensitizes fatigued receptors
        ado_now = field.get(domain, "ADO")
        field.set_level(domain, "ADO", ado_now * (1.0 - self.washout_fraction))
        for rec in receptors_to_restore:
            rec.surface_fraction = 1.0

        return replayed, pruned

    def run_rem(
        self,
        field: ChemicalField,
        domain: str,
        glial_memory: UnifiedGlialMemorySystem,
        shadow_verifier: Callable[[str, str], float],
    ) -> Tuple[int, List[str]]:
        """Phase 2 (REM): High ACh + Zero NE/5-HT -> recombine facts across gap-junction neighbors in shadow mode."""
        field.set_level(domain, "ACh", 0.95)
        field.set_level(domain, "NE", 0.0)
        field.set_level(domain, "5HT", 0.0)

        reached = glial_memory.junctions.diffuse_bfs(domain, initial_signal=1.0)
        neighbors = [d for d in reached if d != domain]
        if not neighbors:
            return 0, []

        local_facts = [f for f in glial_memory.facts.values() if f.domain == domain and f.utility >= 0.50]
        neighbor_facts = [f for f in glial_memory.facts.values() if f.domain in neighbors and f.utility >= 0.50]

        tested = 0
        promoted: List[str] = []
        for lf in local_facts:
            for nf in neighbor_facts:
                tested += 1
                score = shadow_verifier(lf.content, nf.content)
                if score >= self.rem_verify_threshold:
                    fid = f"rem_{lf.fact_id}_{nf.fact_id}"
                    insight = f"{lf.content} + {nf.content}"
                    glial_memory.add_fact(
                        StoredFact(
                            fact_id=fid,
                            domain=domain,
                            memory_type="associative",
                            content=insight,
                            confidence=min(0.95, score),
                            utility=0.80,
                        )
                    )
                    promoted.append(fid)
        return tested, promoted

    def run_sleep_cycle(
        self,
        field: ChemicalField,
        domain: str,
        glial_memory: UnifiedGlialMemorySystem,
        traces: Iterable[EpisodicTrace],
        shadow_verifier: Callable[[str, str], float],
        plan_cache: Dict[str, str] | None = None,
        receptors_to_restore: Iterable[Receptor] = (),
    ) -> SleepReport:
        """Run complete NREM -> REM -> Wake cycle and return structured SleepReport."""
        ado_before = field.get(domain, "ADO")
        replayed, pruned = self.run_nrem(
            field, domain, glial_memory, traces, plan_cache=plan_cache, receptors_to_restore=receptors_to_restore
        )
        tested, promoted = self.run_rem(field, domain, glial_memory, shadow_verifier=shadow_verifier)

        # Wake transition: restore calm alert tonic levels
        field.set_level(domain, "ACh", 0.25)
        field.set_level(domain, "NE", 0.25)
        field.set_level(domain, "5HT", 0.30)
        ado_after = field.get(domain, "ADO")

        return SleepReport(
            domain=domain,
            replayed_plans=replayed,
            pruned_fact_ids=pruned,
            rem_hypotheses_tested=tested,
            rem_insights_promoted=promoted,
            ado_before=ado_before,
            ado_after=ado_after,
        )
