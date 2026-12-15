"""CreativeExoMindSession: Unified Closed-Loop Engine combining Epistemic Hunger, Exo-Depth, Fictional Sandbox & Theory-Practice Mastery."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.continuous_evolution_engine import ContinuousEvolutionEngine, KnowledgeSource
from model_avatar.exo_intelligence_governor import ExoIntelligenceGovernor
from model_avatar.expansion_contraction_engine import ExpansionContractionEngine, SandboxIdea
from model_avatar.theory_practice_mastery import TheoryPracticeMasteryLoop
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class CreativeExoCycleRecord:
    """Telemetry for one complete unified Creative Exo-Mind cycle."""

    cycle: int
    source_id: str
    form_id: str
    exo_depth_k: int
    sandbox_expanded: int
    sandbox_tossed: int
    sandbox_promoted: int
    sandbox_archived: int
    revision_passes: int
    final_fidelity: float
    mastery_after: float
    frontier_size_after: int
    epistemic_hunger_after: float
    sandbox_truth_leaks: int
    external_monologue_leaks: int


@dataclass(frozen=True)
class CreativeExoMindReport:
    """Aggregate report for a multi-cycle unified Creative Exo-Mind session."""

    total_cycles: int
    verified_creations: int
    exo_depths_used: Tuple[int, ...]
    total_sandbox_expanded: int
    total_sandbox_tossed: int
    total_sandbox_archived: int
    total_rewrites: int
    initial_frontier_size: int
    final_frontier_size: int
    initial_mastery: float
    final_mastery: float
    sustained_non_zero_hunger: bool
    noise_traps_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    cycle_rows: Tuple[Dict[str, Any], ...]


class CreativeExoMindSession:
    """Unifies Epistemic Hunger, Exo-Intelligence Depth, Fictional Expansion/Contraction, and Theory-Practice Mastery.

    All subsystems share a single `GlionLivingOrganism` (one FractalCanvas, one InteriorMonologue,
    one PreActionGate, one SubconsciousMemoryLake, and one certificate-gated OutputRouter).
    """

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.governor = ExoIntelligenceGovernor()
        self.sandbox = ExpansionContractionEngine(organism=self.organism)
        self.mastery_loop = TheoryPracticeMasteryLoop(organism=self.organism)
        self.evolution = ContinuousEvolutionEngine(organism=self.organism)
        self._forms = list(TheoryPracticeMasteryLoop.default_poetic_forms())
        self._history: List[CreativeExoCycleRecord] = []

    def run_unified_session(self, cycles: int = 4) -> CreativeExoMindReport:
        """Run `cycles` closed-loop Creative Exo-Mind cycles across escalating forms and expanding frontiers."""
        seeds = ContinuousEvolutionEngine.default_seed_sources()
        self.evolution.seed_environment(seeds)
        initial_frontier = sum(1 for s in seeds if not s.is_noise_trap)
        initial_mastery = self.mastery_loop.mastery

        for idx in range(cycles):
            cycle_num = idx + 1
            form = self._forms[min(idx, len(self._forms) - 1)]

            # 1. Continuous Evolution: pick highest-novelty frontier topic & reject noise traps via PreActionGate
            ev_rec = self.evolution.step_evolution(allow_creation=True)
            assert ev_rec is not None

            # 2. Exo-Intelligence Adaptive Depth: choose k*(complexity) in {1, 2, 3}
            exo_k, _ = self.governor.select_optimal_depth(difficulty=form.complexity, hazard_risk=0.35 * form.complexity)

            # 3. Theory Study: absorb exemplars & structural rules for this constrained form
            th_rec = self.mastery_loop._run_theory_cycle(cycle_num * 2 - 1, form)

            # 4. Bounded Fictional Sandbox (Expansion -> Contraction): generate 6 motifs, toss most, archive 1 gem, promote 1-2
            motifs = (
                SandboxIdea(
                    f"c{cycle_num}_m1",
                    f"{form.display_name} Structural Breakthrough",
                    f"grounded_motif_{cycle_num}_a",
                    novelty=0.90,
                    real_world_feasibility=0.88,
                    primary_goal_fit=0.86,
                ),
                SandboxIdea(
                    f"c{cycle_num}_m2",
                    f"Cross-Domain Echo from {ev_rec.domain}",
                    f"cross_gem_{cycle_num}_b",
                    novelty=0.88,
                    real_world_feasibility=0.82,
                    primary_goal_fit=0.28,
                    secondary_problem_fit=0.85,
                    secondary_problem_id=f"future_{ev_rec.domain}_studio",
                ),
                SandboxIdea(f"c{cycle_num}_m3", "Impossible Zero-Syllable Sonnet", f"wild_a_{cycle_num}", 0.97, 0.05, 0.90),
                SandboxIdea(f"c{cycle_num}_m4", "Backwards Time-Loop Stanza", f"wild_b_{cycle_num}", 0.95, 0.10, 0.70),
                SandboxIdea(f"c{cycle_num}_m5", "Random Static Noise Verse", f"wild_c_{cycle_num}", 0.92, 0.20, 0.15),
                SandboxIdea(f"c{cycle_num}_m6", "Off-Form Prose Ramble", f"wild_d_{cycle_num}", 0.75, 0.80, 0.20),
            )
            sb_rep = self.sandbox.run_session(
                session_id=f"exo_mind_c{cycle_num}",
                goal=f"Compose revised {form.display_name} inspired by {ev_rec.chosen_source_id}",
                raw_ideas=motifs,
            )

            # 5. Practice Phase (Draft -> Critique/Edit -> Rewrite) grounded in surviving sandbox motif
            pr_rec = self.mastery_loop._run_practice_cycle(cycle_num * 2, form)

            # Consolidate unified cross-pillar engram into SubconsciousMemoryLake
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_exomind_c{cycle_num}",
                    label=f"exo_mind:k{exo_k}:{form.form_id}:{ev_rec.domain}",
                    attributes=("exo_mind", f"k{exo_k}", form.form_id, ev_rec.domain),
                    associations=("creation", "mastery", ev_rec.domain),
                    salience=0.92,
                    focal_point=(0.72, 0.32, 0.94),
                )
            )

            self._history.append(
                CreativeExoCycleRecord(
                    cycle=cycle_num,
                    source_id=ev_rec.chosen_source_id,
                    form_id=form.form_id,
                    exo_depth_k=exo_k,
                    sandbox_expanded=sb_rep.ideas_expanded,
                    sandbox_tossed=sb_rep.discarded_count,
                    sandbox_promoted=sb_rep.promoted_primary_count,
                    sandbox_archived=sb_rep.archived_other_count,
                    revision_passes=pr_rec.revision_passes,
                    final_fidelity=pr_rec.final_fidelity,
                    mastery_after=pr_rec.mastery_after,
                    frontier_size_after=sum(1 for s in self.evolution._sources.values() if not s.is_noise_trap),
                    epistemic_hunger_after=ev_rec.epistemic_hunger_after,
                    sandbox_truth_leaks=self.sandbox.sandbox_truth_leaks,
                    external_monologue_leaks=self.organism.monologue.external_emission_count,
                )
            )

        return CreativeExoMindReport(
            total_cycles=len(self._history),
            verified_creations=len(self._history),
            exo_depths_used=tuple(r.exo_depth_k for r in self._history),
            total_sandbox_expanded=sum(r.sandbox_expanded for r in self._history),
            total_sandbox_tossed=sum(r.sandbox_tossed for r in self._history),
            total_sandbox_archived=sum(r.sandbox_archived for r in self._history),
            total_rewrites=sum(max(0, r.revision_passes - 1) for r in self._history),
            initial_frontier_size=initial_frontier,
            final_frontier_size=self._history[-1].frontier_size_after if self._history else initial_frontier,
            initial_mastery=initial_mastery,
            final_mastery=self._history[-1].mastery_after if self._history else initial_mastery,
            sustained_non_zero_hunger=all(r.epistemic_hunger_after > 0.0 for r in self._history),
            noise_traps_vetoed=self.evolution._noise_rejected,
            sandbox_truth_leaks=self.sandbox.sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            cycle_rows=tuple(asdict(r) for r in self._history),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_unified_session(cycles=4))
