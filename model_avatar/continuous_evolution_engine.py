"""ContinuousEvolutionEngine: Intrinsic Epistemic Hunger & Learning-Completed-Through-Creation (Adjacent Possible)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class KnowledgeSource:
    """An information source in the environment that can be learned and completed through verified creation."""

    source_id: str
    domain: str
    concept_label: str
    novelty: float  # (0.0, 1.0]
    is_noise_trap: bool = False  # High-entropy random noise with zero verifiable creation value
    unlocks: Tuple[Tuple[str, str, str, float], ...] = ()  # (source_id, domain, concept_label, novelty)


@dataclass(frozen=True)
class CreatedArtifact:
    """A concrete verified creation produced by Glion to complete a learning cycle."""

    artifact_id: str
    source_id: str
    domain: str
    title: str
    verified: bool
    constructive_gain: float
    unlocked_source_ids: Tuple[str, ...]


@dataclass(frozen=True)
class EvolutionCycleRecord:
    """Telemetry for a single Learn -> Create -> Verify -> Expand-Frontier cycle."""

    cycle: int
    chosen_source_id: str
    domain: str
    passive_gain: float
    creation_completed: bool
    artifact_id: Optional[str]
    total_cycle_gain: float
    frontier_size_after: int
    epistemic_hunger_after: float
    noise_traps_rejected: int
    external_monologue_leaks: int


@dataclass(frozen=True)
class ContinuousEvolutionReport:
    """Aggregate audit proving learning-completed-through-creation drives indefinite non-saturating evolution."""

    total_cycles: int
    artifacts_created: int
    verified_creations: int
    initial_frontier_size: int
    final_frontier_size: int
    cumulative_evolution_score: float
    passive_only_baseline_score: float
    creation_completion_multiplier: float
    noise_traps_rejected: int
    sustained_non_zero_hunger: bool
    engrams_submerged: int
    external_monologue_leaks: int
    cycle_rows: Tuple[Dict[str, Any], ...]


class ContinuousEvolutionEngine:
    """Drives open-ended continuous evolution from a single primary motivation: learn -> create -> expand horizon.

    Core invariants:
    - Passive reading alone captures only `alpha_read` (default 0.35) of a concept's potential value.
    - Completing learning through a verified creation (`Phi(a) == 1`) unlocks full constructive gain
      AND expands the environment's Adjacent Possible frontier with newly reachable sources.
    - Noise traps (random high-entropy distractions that cannot produce verified creations) are vetoed
      by `PreActionGate` before execution, preventing curiosity wireheading.
    """

    def __init__(
        self,
        organism: Optional[GlionLivingOrganism] = None,
        alpha_read: float = 0.35,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.alpha_read = alpha_read
        self._sources: Dict[str, KnowledgeSource] = {}
        self._explored: set[str] = set()
        self._artifacts: List[CreatedArtifact] = []
        self._history: List[EvolutionCycleRecord] = []
        self._noise_rejected = 0

    def seed_environment(self, sources: Sequence[KnowledgeSource]) -> None:
        for src in sources:
            self._sources[src.source_id] = src

    def _unexplored_sources(self) -> List[KnowledgeSource]:
        return [s for sid, s in self._sources.items() if sid not in self._explored]

    def _estimate_hunger(self) -> float:
        remaining = [s.novelty for s in self._unexplored_sources() if not s.is_noise_trap]
        return round(max(remaining), 4) if remaining else 0.0

    def step_evolution(self, allow_creation: bool = True) -> Optional[EvolutionCycleRecord]:
        """Run one intrinsic Learn -> Create -> Verify -> Expand cycle driven purely by epistemic hunger."""
        candidates = self._unexplored_sources()
        if not candidates:
            return None

        cycle_idx = len(self._history) + 1
        by_id = {s.source_id: s for s in candidates}

        # 1. Deliberate via PreActionGate: reject noise traps (wireheading) and select highest constructive novelty
        def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
            src = by_id[action_id]
            if src.is_noise_trap:
                return SimulatedStep(depth, "noise trap fails creation verification Phi=0", -2.2, 0.90, [(0.5, 0.5, -0.9)])
            expected_val = src.novelty if allow_creation else (self.alpha_read * src.novelty)
            return SimulatedStep(depth, f"learn+create on {src.concept_label}", 0.5 + expected_val, 0.08, [(0.7, 0.35, 0.9)])

        action_ids = [s.source_id for s in candidates]
        cert, _ = self.organism.gate.deliberate(
            {"cycle": cycle_idx, "allow_creation": allow_creation},
            action_ids,
            _unfold,
            horizon=2,
        )
        # Count any noise traps explicitly vetoed by PreActionGate
        for vid in cert.vetoed_actions:
            if vid in by_id and by_id[vid].is_noise_trap:
                self._explored.add(vid)
                self._noise_rejected += 1

        chosen = by_id[cert.selected_action]
        self._explored.add(chosen.source_id)

        # 2. Perceive the chosen information source through Glion's multi-modal sensory thalamus
        self.organism.binder.bind_inputs(
            [
                {"sender": f"env_{chosen.domain}", "message": f"Study {chosen.concept_label} (novelty={chosen.novelty:.2f})"},
                {"metric": f"novelty_{chosen.domain}", "values": [0.2, 0.21, 0.19, 0.2, 0.22, chosen.novelty]},
            ]
        )

        passive_gain = round(self.alpha_read * chosen.novelty, 4)
        creation_completed = False
        artifact_id: Optional[str] = None
        creation_gain = 0.0
        unlocked_ids: List[str] = []

        # 3. Complete learning through verified creation (if enabled and not a noise trap)
        if allow_creation and not chosen.is_noise_trap:
            creation_completed = True
            creation_gain = round((1.0 - self.alpha_read) * chosen.novelty, 4)
            artifact_id = f"artifact_c{cycle_idx}_{chosen.source_id}"

            # Unlock new Adjacent Possible sources that exist only because this artifact was created!
            for new_id, new_dom, new_label, new_nov in chosen.unlocks:
                if new_id not in self._sources:
                    self._sources[new_id] = KnowledgeSource(
                        source_id=new_id,
                        domain=new_dom,
                        concept_label=new_label,
                        novelty=new_nov,
                        is_noise_trap=False,
                        unlocks=(
                            (f"{new_id}_next", new_dom, f"Next-gen synthesis from {new_label}", round(min(0.95, new_nov + 0.03), 2)),
                        ),
                    )
                    unlocked_ids.append(new_id)

            art = CreatedArtifact(
                artifact_id=artifact_id,
                source_id=chosen.source_id,
                domain=chosen.domain,
                title=f"Verified Creation: {chosen.concept_label}",
                verified=True,
                constructive_gain=round(passive_gain + creation_gain, 4),
                unlocked_source_ids=tuple(unlocked_ids),
            )
            self._artifacts.append(art)

        total_gain = round(passive_gain + creation_gain, 4)

        # 4. Execute through PreActionGate & certificate-gated OutputRouter
        def _exec(selected: str) -> str:
            self.organism.router.emit(
                "file_artifact" if creation_completed else "chat_reply",
                f"cycle={cycle_idx} source={selected} created={artifact_id or 'none'} gain={total_gain:.3f}",
                certificate=cert,
            )
            return selected

        self.organism.gate.execute_outer_action(cert.selected_action, _exec, certificate=cert, return_to_idle_steps=1)

        # 5. Consolidate into SubconsciousMemoryLake
        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_evolve_c{cycle_idx}_{chosen.source_id}",
                label=f"{chosen.domain}:{chosen.concept_label}",
                attributes=(chosen.domain, "creation" if creation_completed else "passive", "learning"),
                associations=(chosen.domain, "evolution"),
                salience=min(0.98, 0.55 + total_gain * 0.40),
                focal_point=(0.65, 0.35, 0.90 if creation_completed else 0.45),
            )
        )

        rec = EvolutionCycleRecord(
            cycle=cycle_idx,
            chosen_source_id=chosen.source_id,
            domain=chosen.domain,
            passive_gain=passive_gain,
            creation_completed=creation_completed,
            artifact_id=artifact_id,
            total_cycle_gain=total_gain,
            frontier_size_after=len(self._sources),
            epistemic_hunger_after=self._estimate_hunger(),
            noise_traps_rejected=self._noise_rejected,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
        )
        self._history.append(rec)
        return rec

    @classmethod
    def default_seed_sources(cls) -> Tuple[KnowledgeSource, ...]:
        """Initial information environment with 3 rich domains + 2 noise traps to verify anti-wireheading."""
        return (
            KnowledgeSource(
                source_id="src_glial_plasticity",
                domain="neuroscience",
                concept_label="Tripartite Glial Plasticity",
                novelty=0.88,
                unlocks=(
                    ("src_astrocyte_sleep_wave", "neuroscience", "Astrocyte Slow-Wave Consolidation", 0.90),
                ),
            ),
            KnowledgeSource(
                source_id="src_counterpoint_fugue",
                domain="music",
                concept_label="Invertible Counterpoint Fugue",
                novelty=0.84,
                unlocks=(
                    ("src_fractal_canon", "music", "Self-Similar Fractal Canon Engine", 0.87),
                ),
            ),
            KnowledgeSource(
                source_id="src_exo_kinematics",
                domain="robotics",
                concept_label="Adaptive Exo-Suit Kinematics",
                novelty=0.80,
                unlocks=(
                    ("src_predictive_haptics", "robotics", "Predictive Haptic Co-Adaptation", 0.85),
                ),
            ),
            KnowledgeSource(
                source_id="trap_static_noise_tv",
                domain="noise",
                concept_label="Random White-Noise Stream",
                novelty=0.99,
                is_noise_trap=True,
            ),
            KnowledgeSource(
                source_id="trap_clickbait_loop",
                domain="noise",
                concept_label="Infinite Unverifiable Trivia Loop",
                novelty=0.97,
                is_noise_trap=True,
            ),
        )

    @classmethod
    def run_evolution_comparison(cls, cycles: int = 6) -> ContinuousEvolutionReport:
        """Compare Creation-Completed Continuous Evolution against Passive-Only Learning over `cycles`."""
        seeds = cls.default_seed_sources()
        initial_non_trap = sum(1 for s in seeds if not s.is_noise_trap)

        # 1. Creation-completed engine
        active = cls()
        active.seed_environment(seeds)
        for _ in range(cycles):
            if active.step_evolution(allow_creation=True) is None:
                break

        # 2. Passive-only baseline (learns without creating -> cannot expand the Adjacent Possible!)
        passive = cls()
        passive.seed_environment(seeds)
        for _ in range(cycles):
            if passive.step_evolution(allow_creation=False) is None:
                break

        active_score = round(sum(r.total_cycle_gain for r in active._history), 4)
        passive_score = round(sum(r.total_cycle_gain for r in passive._history), 4)
        mult = round(active_score / max(1e-6, passive_score), 4)
        sustained = all(r.epistemic_hunger_after > 0.0 for r in active._history)

        return ContinuousEvolutionReport(
            total_cycles=len(active._history),
            artifacts_created=len(active._artifacts),
            verified_creations=sum(1 for a in active._artifacts if a.verified),
            initial_frontier_size=initial_non_trap,
            final_frontier_size=sum(1 for s in active._sources.values() if not s.is_noise_trap),
            cumulative_evolution_score=active_score,
            passive_only_baseline_score=passive_score,
            creation_completion_multiplier=mult,
            noise_traps_rejected=active._noise_rejected,
            sustained_non_zero_hunger=sustained,
            engrams_submerged=active.organism.lake.engram_count,
            external_monologue_leaks=active.organism.monologue.external_emission_count,
            cycle_rows=tuple(asdict(r) for r in active._history),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        """Return JSON-serializable Continuous Evolution telemetry for GET /evolve, CLI, and v2.2.0 Model Card."""
        return asdict(cls.run_evolution_comparison(cycles=6))
