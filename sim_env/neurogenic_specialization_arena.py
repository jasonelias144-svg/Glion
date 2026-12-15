"""Live Neurogenesis & Specialist Graduation Arena: unseen domain surprise -> RGP spawn -> shadow probation -> socket graduation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple

from fractal_chem import CallableModelAdapter, ChemicalTierRouter, ModelCapability
from neurogenesis import NeurogenicNiche
from sim_env.developmental_organism import DevelopmentalOrganism


@dataclass(frozen=True)
class NeurogenicTask:
    """Objective task in an unseen domain (sql_graph) with programmatic verifier."""

    task_id: str
    prompt: str
    verifier: Callable[[str], bool]


@dataclass(frozen=True)
class NeurogenicEvolutionReport:
    """End-to-end telemetry proving unseen-domain neurogenesis, mutant apoptosis, and live graduation."""

    domain: str
    baseline_passed: int
    total_tasks: int
    spawned_candidates: List[str]
    reaped_mutants: List[str]
    graduated_specialists: List[str]
    post_graduation_passed: int
    routed_specialist_id: str
    rgp_peak_competence: float


class NeurogenicSpecializationArena:
    """Drives Glion through unseen-domain surprise, RGP spawning, bad-mutant apoptosis, and live Order-1 graduation."""

    DOMAIN = "sql_graph"

    def __init__(self) -> None:
        self.tasks: List[NeurogenicTask] = [
            NeurogenicTask(
                task_id="sql_join_sum",
                prompt="SQL_GRAPH: SUM(amt) for tier='gold' over orders=[(1,120),(2,50),(1,85),(3,45)] users=[(1,gold),(2,silver),(3,gold)]",
                verifier=lambda out: self._clean(out) == "250",
            ),
            NeurogenicTask(
                task_id="graph_cycle",
                prompt="SQL_GRAPH: Directed edges A->B, B->C, C->A, C->D. Return CYCLE or DAG.",
                verifier=lambda out: self._clean(out).upper() == "CYCLE",
            ),
            NeurogenicTask(
                task_id="graph_bipartite",
                prompt="SQL_GRAPH: Undirected cycle 1-2-3-4-1. Return BIPARTITE or NON_BIPARTITE.",
                verifier=lambda out: self._clean(out).upper() == "BIPARTITE",
            ),
            NeurogenicTask(
                task_id="sql_second_distinct",
                prompt="SQL_GRAPH: Second-highest distinct score from [88, 95, 91, 95]. Return integer.",
                verifier=lambda out: self._clean(out) == "91",
            ),
        ]

    @staticmethod
    def _clean(raw: str) -> str:
        text = raw.strip()
        if text.upper().startswith("ACTION:"):
            return text.split(":", 1)[1].strip()
        return text

    def run_evolution(
        self,
        organism: DevelopmentalOrganism,
        generalist_slot: str,
        mutant_factory: Callable[[str], Callable[[str], Tuple[str, float]]],
    ) -> NeurogenicEvolutionReport:
        """Execute baseline failure -> chronic NE/ACh surprise -> RGP spawn -> shadow probation -> live graduation."""
        # Ensure unseen domain exists in chemical field
        if self.DOMAIN not in organism.field.domains:
            organism.field.domains.append(self.DOMAIN)
            for chem in organism.field.taus:
                init_val = 0.05 if chem == "ADO" else 0.20
                organism.field.set_level(self.DOMAIN, chem, init_val, sync_baseline=True)

        # Phase 1: Baseline generalist evaluation on unseen domain
        baseline_passed = 0
        for task in self.tasks:
            inv = organism.socket_pool.invoke(generalist_slot, self.DOMAIN, task.prompt)
            passed = task.verifier(inv.payload)
            if passed:
                baseline_passed += 1
            else:
                organism.immune_guard.evaluate(
                    specialist_id=generalist_slot,
                    reported_confidence=inv.confidence,
                    external_verification=0.0,
                    raw_da_contrast=0.0,
                )
                # Chronic failure in unseen domain drives sustained NE + ACh surprise
                organism.field.set_level(self.DOMAIN, "NE", 1.30)
                organism.field.set_level(self.DOMAIN, "ACh", 1.20)
                organism.field.set_level(self.DOMAIN, "ADO", 0.05)

        # Phase 2: NeurogenicNiche integrates RGP ODE and spawns probationary mutants
        niche = NeurogenicNiche(
            domain=self.DOMAIN,
            chem_field=organism.field,
            glial_memory=organism.memory,
            max_probation_slots=2,
        )
        spawned: List[str] = []
        peak_comp = niche.rgp.competence

        for _ in range(12):
            organism.field.set_level(self.DOMAIN, "NE", 1.30)
            organism.field.set_level(self.DOMAIN, "ACh", 1.20)
            organism.field.set_level(self.DOMAIN, "ADO", 0.05)
            cand = niche.tick_and_maybe_spawn(mutant_factory, dt=1.0)
            peak_comp = max(peak_comp, niche.rgp.competence)
            if cand is not None:
                spawned.append(cand.candidate_id)
            if len(spawned) >= 2:
                break

        # Shadow-evaluate all probationary candidates across the unseen-domain tasks
        organism.field.set_level(self.DOMAIN, "DA", 0.90)
        for task in self.tasks:
            if not niche.probationary:
                break
            outcomes: Dict[str, bool] = {}
            for cid, cand in list(niche.probationary.items()):
                payload, _conf = cand.fn(task.prompt)
                outcomes[cid] = task.verifier(payload)
            niche.evaluate_shadow(task.prompt, outcomes)

        # Graduate mature specialists into Glion's live Order1SocketPool
        graduated = sorted(niche.live_registry.keys())
        for gid in graduated:
            spec = niche.live_registry[gid]
            organism.register_specialist(
                gid,
                CallableModelAdapter(spec.fn, ModelCapability(gid, "midweight", 0.22)),
            )

        # Phase 3: Re-evaluate unseen domain via ChemicalTierRouter with newly graduated specialist
        router = ChemicalTierRouter()
        candidates = [generalist_slot] + graduated
        organism.field.set_level(self.DOMAIN, "NE", 1.15)
        organism.field.set_level(self.DOMAIN, "ACh", 1.10)
        organism.field.set_level(self.DOMAIN, "ADO", 0.05)
        decision = router.select(
            self.DOMAIN,
            "sql_graph_eval",
            candidates,
            organism.field,
            organism.socket_pool,
            organism.immune_guard,
        )
        chosen_slot = decision.selected_specialist_id or generalist_slot

        post_passed = 0
        for task in self.tasks:
            inv = organism.socket_pool.invoke(chosen_slot, self.DOMAIN, task.prompt)
            if task.verifier(inv.payload):
                post_passed += 1

        return NeurogenicEvolutionReport(
            domain=self.DOMAIN,
            baseline_passed=baseline_passed,
            total_tasks=len(self.tasks),
            spawned_candidates=spawned,
            reaped_mutants=list(niche.reaped_ids),
            graduated_specialists=graduated,
            post_graduation_passed=post_passed,
            routed_specialist_id=chosen_slot,
            rgp_peak_competence=peak_comp,
        )
