"""Deliberative Open-Ended World Runner: Inner Theater + Subconscious Lake + Purpose-Aligned Intuition driving OpenEndedChallengeWorld."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    IntuitionEngine,
    MemoryEngram,
    PreActionGate,
    SimulatedStep,
    SubconsciousCheckpointStore,
    SubconsciousMemoryLake,
    TelosGoalSpec,
    TelosIntuitionCoupler,
)
from sim_env.open_ended_challenge_world import OpenEndedChallengeWorld, SelfDesignedChallenge


@dataclass(frozen=True)
class DeliberativeLevelRecord:
    """Telemetry for a single level solved through the conscious-subconscious Inner Theater."""

    level: int
    challenge_id: str
    domain: str
    complexity_score: float
    cost_ceiling: float
    actual_cost: float
    cost_ratio: float
    selected_strategy: str
    vetoed_strategies: List[str]
    intuition_clue: str
    intuition_alignment: float
    engrams_in_lake: int
    solved: bool


@dataclass(frozen=True)
class DeliberativeWorldReport:
    """Summary of an N-level conscious-subconscious developmental climb."""

    records: List[DeliberativeLevelRecord]
    levels_solved: int
    total_impulses_vetoed: int
    intuition_guided_levels: int
    engrams_consolidated: int
    early_mean_cost_ratio: float
    late_mean_cost_ratio: float
    external_monologue_leaks: int
    conscious_queries_issued: int


class DeliberativeOpenWorldRunner:
    """Connects Glion's Inner Theater & Subconscious Lake to OpenEndedChallengeWorld.

    For every self-designed challenge C_k:
    1. Syncs hidden primary purpose to C_k via TelosIntuitionCoupler.
    2. Pulses unprompted purpose-aligned intuition from prior submerged challenges.
    3. Mentally simulates candidate strategies on FractalCanvas via PreActionGate,
       vetoing impulsive shortcuts before executing C_k in the outer world.
    4. Consolidates solved C_k as a new linked MemoryEngram below the surface,
       compounding intuitive efficiency on harder future levels.
    """

    def __init__(self, seed: int = 42) -> None:
        self.canvas = FractalCanvas(height=8, width=24, octaves=4)
        self.monologue = InteriorMonologue()
        self.lake = SubconsciousMemoryLake(surface_threshold=0.68)
        self.intuition = IntuitionEngine(
            lake=self.lake,
            canvas=self.canvas,
            monologue=self.monologue,
            intuition_threshold=0.48,
        )
        self.coupler = TelosIntuitionCoupler(intuition=self.intuition, alignment_threshold=0.30)
        self.gate = PreActionGate(canvas=self.canvas, monologue=self.monologue)

        self._active_strategy: str = "methodical_solve"
        self._domain_last_engram: Dict[str, str] = {}
        self.world = OpenEndedChallengeWorld(seed=seed, solver_fn=self._strategy_aware_solver)

    def _strategy_aware_solver(self, ch: SelfDesignedChallenge) -> Dict[str, Any]:
        """Execute the strategy selected by PreActionGate on challenge C_k."""
        base = OpenEndedChallengeWorld._default_glion_solver(ch)
        if self._active_strategy == "intuitive_decomposition":
            # Intuition-guided reuse of prior domain structure cuts metabolic cost further
            base["cost"] = round(max(0.02, ch.cost_ceiling * 0.72), 4)
        else:
            base["cost"] = round(max(0.03, ch.cost_ceiling * 0.90), 4)
        return base

    def _consolidate_engram(self, ch: SelfDesignedChallenge, actual_cost: float) -> None:
        """Submerge a solved challenge into the SubconsciousMemoryLake and link within its domain."""
        eid = f"engram_L{ch.level:03d}_{ch.domain}"
        spec_type = str(ch.problem_spec.get("type", "general"))
        engram = MemoryEngram(
            engram_id=eid,
            label=f"L{ch.level} {ch.domain} {spec_type} pattern",
            attributes=(ch.domain, spec_type, "verified", "decompose", "invariant", f"level_{ch.level}"),
            associations=(ch.domain, "mastered"),
            salience=min(0.95, 0.80 + 0.015 * ch.level),
            focal_point=(0.2 + 0.15 * ((ch.level - 1) % 4), 0.45, 0.85),
        )
        self.lake.store_engram(engram)
        prev_eid = self._domain_last_engram.get(ch.domain)
        if prev_eid is not None:
            self.lake.link_engrams(prev_eid, eid, weight=0.65)
        self._domain_last_engram[ch.domain] = eid

    def run_deliberative_climb(self, levels: int = 8) -> DeliberativeWorldReport:
        """Run N monotonically harder self-designed levels with strict inner simulation before outer action."""
        records: List[DeliberativeLevelRecord] = []
        total_vetoed = 0
        intuition_guided = 0

        for _ in range(levels):
            # Ensure current challenge C_k is designed before deliberation
            if self.world.current_challenge is None:
                self.world.current_challenge = self.world.design_challenge(self.world.current_level)
            ch = self.world.current_challenge
            spec_type = str(ch.problem_spec.get("type", "general"))

            # 1. Bind hidden primary purpose to C_k
            self.coupler.sync_primary_purpose(
                TelosGoalSpec(
                    goal_id=ch.challenge_id,
                    target_domain=ch.domain,
                    tier=ch.level,
                    purpose_cues=f"{spec_type} verified decompose invariant",
                    priority=0.92,
                )
            )

            # 2. Pulse spontaneous purpose-aligned intuition (zero conscious query)
            nudges = self.coupler.pulse_aligned_intuition(ticks=5) if self.lake.engram_count > 0 else []
            top_nudge = nudges[0] if nudges else None
            top_align = (
                self.coupler.aligned_events[-1].hidden_alignment_score
                if top_nudge is not None and self.coupler.aligned_events
                else 0.0
            )

            # 3. Pre-action mental simulation on FractalCanvas & InteriorMonologue
            candidates = ["impulsive_shortcut", "methodical_solve"]
            if top_nudge is not None:
                candidates.append("intuitive_decomposition")

            def unfold_strategy(_state: Dict[str, object], action_id: str, depth: int) -> SimulatedStep:
                if action_id == "impulsive_shortcut":
                    if depth == 1:
                        return SimulatedStep(depth, "skip verification steps", 0.90, 0.25, [(0.75, 0.35, 0.80)])
                    return SimulatedStep(depth, "AST predicate & edge-case failure", -3.80, 0.90, [(0.50, 0.50, -0.95)])
                if action_id == "intuitive_decomposition":
                    return SimulatedStep(depth, "reuses intuitive domain pattern at low cost", 1.05, 0.06, [(0.70, 0.35, 0.95)])
                return SimulatedStep(depth, "full methodical verification", 0.78, 0.09, [(0.55, 0.45, 0.80)])

            cert, _ = self.gate.deliberate(
                {"challenge_id": ch.challenge_id, "domain": ch.domain, "complexity": ch.complexity_score},
                candidates,
                unfold_strategy,
                horizon=2,
            )
            total_vetoed += len(cert.vetoed_actions)

            # 4. Execute outer challenge strictly AFTER deliberation certificate
            def _execute_world(selected_action: str) -> Any:
                self._active_strategy = selected_action
                return self.world.step()

            outcome = self.gate.execute_outer_action(
                cert.selected_action,
                executor=_execute_world,
                certificate=cert,
                return_to_idle_steps=2,
            )

            if cert.selected_action == "intuitive_decomposition":
                intuition_guided += 1
                if top_nudge is not None:
                    self.intuition.respond_to_suggestion(
                        top_nudge, decision="follow", outcome_value=0.95 if outcome.solved else 0.15
                    )

            # 5. Submerge solved challenge into SubconsciousMemoryLake for future intuition
            if outcome.solved:
                self._consolidate_engram(ch, outcome.actual_cost)

            ratio = round(outcome.actual_cost / max(1e-6, outcome.cost_ceiling), 4)
            records.append(
                DeliberativeLevelRecord(
                    level=outcome.level,
                    challenge_id=outcome.challenge_id,
                    domain=outcome.domain,
                    complexity_score=outcome.complexity_score,
                    cost_ceiling=outcome.cost_ceiling,
                    actual_cost=outcome.actual_cost,
                    cost_ratio=ratio,
                    selected_strategy=cert.selected_action,
                    vetoed_strategies=list(cert.vetoed_actions),
                    intuition_clue=top_nudge.clue_label if top_nudge is not None else "",
                    intuition_alignment=top_align,
                    engrams_in_lake=self.lake.engram_count,
                    solved=outcome.solved,
                )
            )

        mid = max(1, len(records) // 2)
        early_ratio = sum(r.cost_ratio for r in records[:mid]) / mid
        late_ratio = sum(r.cost_ratio for r in records[mid:]) / max(1, len(records) - mid)

        return DeliberativeWorldReport(
            records=records,
            levels_solved=sum(1 for r in records if r.solved),
            total_impulses_vetoed=total_vetoed,
            intuition_guided_levels=intuition_guided,
            engrams_consolidated=self.lake.engram_count,
            early_mean_cost_ratio=round(early_ratio, 4),
            late_mean_cost_ratio=round(late_ratio, 4),
            external_monologue_leaks=self.monologue.external_emission_count,
            conscious_queries_issued=self.monologue.count_by_role("query"),
        )

    def save_checkpoint(self, path: str | Path, signing_secret: Optional[str] = None) -> Path:
        """Save HMAC-signed combined snapshot of SubconsciousMemoryLake, IntuitionEngine & OpenEndedChallengeWorld."""
        payload: Dict[str, Any] = {
            "schema_version": "1.0",
            "architecture": "glion_deliberative_open_world",
            "seed": self.world.seed,
            "domain_last_engram": dict(self._domain_last_engram),
            "mind": SubconsciousCheckpointStore.export_mind_snapshot(self.lake, self.intuition),
            "world": self.world.snapshot(),
        }
        return SubconsciousCheckpointStore.save_checkpoint(path, payload, signing_secret=signing_secret)

    @classmethod
    def load_checkpoint(
        cls,
        path: str | Path,
        signing_secret: Optional[str] = None,
    ) -> "DeliberativeOpenWorldRunner":
        """Verify HMAC signature and restore Glion's subconscious memory, intuition priors, and open-world state."""
        raw = SubconsciousCheckpointStore.load_checkpoint(path, signing_secret=signing_secret)
        runner = cls(seed=int(raw.get("seed", 42)))
        SubconsciousCheckpointStore.restore_mind_snapshot(raw["mind"], runner.lake, runner.intuition)
        runner._domain_last_engram = dict(raw.get("domain_last_engram", {}))

        # Restore OpenEndedChallengeWorld state via a temporary in-memory/file roundtrip or direct fields
        world_snap = raw["world"]
        runner.world.current_level = int(world_snap["current_level"])
        runner.world.current_challenge = None
        runner.world._last_winning_output = world_snap.get("last_winning_output")
        return runner
