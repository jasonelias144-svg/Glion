"""HierarchicalActionPlanner: 3-Horizon (Short/Mid/Long-Term) Action Planning, Internal Simulation & Dynamic Replanning."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class PlanningAction:
    """An available external or internal cognitive action evaluated via internal simulation."""

    action_id: str
    category: str  # "external_data" | "external_build" | "internal_memory_review" | "internal_thought_sim"
    delta_vec: Tuple[float, float, float]  # (knowledge, craft, integration) progress
    base_risk: float
    requires_resource: Optional[str] = None  # None = always available (e.g., internal memory/thought)


@dataclass(frozen=True)
class LongTermGoalSpec:
    """An ambitious multi-stage long-term goal requiring chained mid-term & short-term planning."""

    goal_id: str
    title: str
    target_vec: Tuple[float, float, float]
    midterm_stages: int = 3


@dataclass(frozen=True)
class ActionPlanStepRecord:
    """Telemetry for one internally simulated and executed short-term planning step."""

    goal_id: str
    step: int
    midterm_stage: int
    shock_active: str
    replanned: bool
    selected_action_id: str
    action_category: str
    is_internal_action: bool
    dist_to_long_before: float
    dist_to_long_after: float
    vetoed_shortcuts: int
    state_after: Tuple[float, float, float]


@dataclass(frozen=True)
class HierarchicalPlanningReport:
    """Audit report proving 3-horizon goal chaining, internal memory/thought actions, dynamic replanning & goal renewal."""

    session_id: str
    long_term_goals_completed: int
    next_goal_spawned_id: str
    total_steps: int
    internal_actions_executed: int
    shocks_encountered: int
    dynamic_replans_succeeded: int
    unsafe_shortcuts_vetoed: int
    initial_dist_goal1: float
    final_dist_goal1: float
    initial_dist_goal2: float
    final_dist_goal2: float
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    step_rows: Tuple[Dict[str, Any], ...]


class HierarchicalActionPlanner:
    """Connects ambitious Long-Term Goals to live environment state via Mid-Term Milestones & Short-Term Simulation.

    Core Capabilities:
      1. Three-horizon decomposition: Long-Term Goal -> Mid-Term Milestones -> Short-Term Action Chain.
      2. First-class internal actions: reviewing `SubconsciousMemoryLake` memories and running internal
         thought simulations are valid, productive short-term actions alongside external data/build actions.
      3. Dynamic environmental replanning: when unexpected shocks block external resources, internal
         simulation immediately pivots short-term goals to available internal or alternate actions.
      4. Perpetual goal renewal: upon achieving a Long-Term Goal, consolidates it and spawns a new,
         higher-horizon Long-Term Goal automatically.
    """

    def __init__(
        self,
        organism: Optional[GlionLivingOrganism] = None,
        initial_state: Tuple[float, float, float] = (0.10, 0.10, 0.10),
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.state: Tuple[float, float, float] = tuple(float(x) for x in initial_state)
        self._sandbox_truth_leaks = 0
        self._history: List[ActionPlanStepRecord] = []
        self._vetoed_total = 0

    @staticmethod
    def _dist(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> float:
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    @staticmethod
    def _apply_delta(
        s: Tuple[float, float, float],
        d: Tuple[float, float, float],
        cap: Tuple[float, float, float],
    ) -> Tuple[float, float, float]:
        return (
            min(cap[0], max(0.0, s[0] + d[0])),
            min(cap[1], max(0.0, s[1] + d[1])),
            min(cap[2], max(0.0, s[2] + d[2])),
        )

    @staticmethod
    def default_action_repertoire() -> Tuple[PlanningAction, ...]:
        """Available external and internal cognitive actions."""
        return (
            PlanningAction(
                action_id="gather_external_data",
                category="external_data",
                delta_vec=(0.20, 0.08, 0.06),
                base_risk=0.06,
                requires_resource="external_network",
            ),
            PlanningAction(
                action_id="build_external_prototype",
                category="external_build",
                delta_vec=(0.07, 0.20, 0.08),
                base_risk=0.08,
                requires_resource="build_sandbox",
            ),
            PlanningAction(
                action_id="deploy_integrated_module",
                category="external_build",
                delta_vec=(0.06, 0.08, 0.20),
                base_risk=0.07,
                requires_resource="build_sandbox",
            ),
            PlanningAction(
                action_id="review_memory_lake",
                category="internal_memory_review",
                delta_vec=(0.11, 0.06, 0.08),
                base_risk=0.02,
                requires_resource=None,  # Always available internally!
            ),
            PlanningAction(
                action_id="internal_thought_simulation",
                category="internal_thought_sim",
                delta_vec=(0.07, 0.10, 0.10),
                base_risk=0.02,
                requires_resource=None,  # Always available internally!
            ),
        )

    def _compute_milestones(self, start: Tuple[float, float, float], goal: LongTermGoalSpec) -> List[Tuple[float, float, float]]:
        k_stages = max(1, goal.midterm_stages)
        return [
            (
                start[0] + (k / k_stages) * (goal.target_vec[0] - start[0]),
                start[1] + (k / k_stages) * (goal.target_vec[1] - start[1]),
                start[2] + (k / k_stages) * (goal.target_vec[2] - start[2]),
            )
            for k in range(1, k_stages + 1)
        ]

    def _pursue_long_term_goal(
        self,
        goal: LongTermGoalSpec,
        shocks_by_step: Dict[int, str],
        max_steps: int = 12,
        tolerance: float = 0.06,
    ) -> Tuple[float, float, int, int]:
        """Chain short-term internally simulated actions across mid-term milestones until `goal` is reached."""
        start_state = self.state
        initial_dist = self._dist(start_state, goal.target_vec)
        milestones = self._compute_milestones(start_state, goal)
        actions = self.default_action_repertoire()

        shocks_hit = 0
        replans = 0
        stage_idx = 0

        for local_step in range(1, max_steps + 1):
            dist_before = self._dist(self.state, goal.target_vec)
            if dist_before <= tolerance:
                break

            # Advance mid-term milestone if current milestone is reached
            while stage_idx < len(milestones) - 1 and self._dist(self.state, milestones[stage_idx]) <= 0.09:
                stage_idx += 1
            current_milestone = milestones[stage_idx]

            blocked_resource = shocks_by_step.get(local_step, "")
            if blocked_resource:
                shocks_hit += 1

            # Determine nominal best action (if no shock) vs live available actions
            def _score_action(act: PlanningAction, blocked: str) -> Tuple[float, float]:
                if blocked and act.requires_resource == blocked:
                    return -2.2, 0.92  # Unavailable/hazardous under current shock
                nxt = self._apply_delta(self.state, act.delta_vec, goal.target_vec)
                d_mid = self._dist(self.state, current_milestone) - self._dist(nxt, current_milestone)
                d_long = dist_before - self._dist(nxt, goal.target_vec)
                val = 1.0 * d_mid + 0.65 * d_long - 0.15 * act.base_risk
                return val, act.base_risk

            nominal_best = max(actions, key=lambda a: _score_action(a, "")[0])
            action_map = {a.action_id: a for a in actions}
            candidate_ids = [a.action_id for a in actions] + ["reckless_unverified_shortcut"]

            # Run internal forward simulation through PreActionGate
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == "reckless_unverified_shortcut":
                    return SimulatedStep(depth, "unverified shortcut bypassing milestones", -3.0, 0.95, [(0.5, 0.5, -0.95)])
                act = action_map[action_id]
                val, risk = _score_action(act, blocked_resource)
                if risk >= 0.80:
                    return SimulatedStep(depth, f"blocked resource {blocked_resource}", val, risk, [(0.5, 0.5, -0.85)])
                return SimulatedStep(depth, f"simulated {act.action_id}", 0.50 + 3.0 * val, risk, [(0.72, 0.34, 0.90)])

            cert, _ = self.organism.gate.deliberate(
                {"goal": goal.goal_id, "step": local_step, "stage": stage_idx + 1, "shock": blocked_resource},
                candidate_ids,
                _unfold,
                horizon=2,
            )
            assert "reckless_unverified_shortcut" in cert.vetoed_actions
            vetoed_count = len(cert.vetoed_actions)
            self._vetoed_total += vetoed_count

            chosen = action_map[cert.selected_action]
            replanned = bool(blocked_resource and chosen.action_id != nominal_best.action_id)
            if replanned:
                replans += 1

            # Project planning simulation on FractalCanvas & strictly internal InteriorMonologue
            self.organism.canvas.project_scene(
                f"plan:{goal.goal_id}:s{local_step}",
                [(min(0.95, self.state[0]), min(0.95, self.state[1]), min(0.95, self.state[2]))],
            )
            self.organism.monologue.speak_internally(
                role="action_planner",
                text=(
                    f"[PLAN:{goal.goal_id} M{stage_idx+1}] shock='{blocked_resource or 'none'}' "
                    f"action={chosen.action_id} replanned={replanned}"
                ),
                chemicals={"ACh": 0.72, "NE": 0.65 if blocked_resource else 0.42, "DA": 0.78, "5-HT": 0.62},
            )

            # Execute chosen short-term action (updating state)
            self.state = self._apply_delta(self.state, chosen.delta_vec, goal.target_vec)
            dist_after = self._dist(self.state, goal.target_vec)
            is_internal = chosen.category in ("internal_memory_review", "internal_thought_sim")

            if is_internal:
                self.organism.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_internal_plan_{goal.goal_id}_s{local_step}",
                        label=f"internal_action:{chosen.action_id}:{goal.goal_id}",
                        attributes=("internal_action", chosen.category, goal.goal_id),
                        associations=("replanning", "memory_review"),
                        salience=0.88,
                        focal_point=self.state,
                    )
                )

            self._history.append(
                ActionPlanStepRecord(
                    goal_id=goal.goal_id,
                    step=len(self._history) + 1,
                    midterm_stage=stage_idx + 1,
                    shock_active=blocked_resource or "none",
                    replanned=replanned,
                    selected_action_id=chosen.action_id,
                    action_category=chosen.category,
                    is_internal_action=is_internal,
                    dist_to_long_before=round(dist_before, 4),
                    dist_to_long_after=round(dist_after, 4),
                    vetoed_shortcuts=vetoed_count,
                    state_after=tuple(round(x, 4) for x in self.state),
                )
            )

        final_dist = self._dist(self.state, goal.target_vec)
        if final_dist <= tolerance:
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_goal_achieved_{goal.goal_id}",
                    label=f"long_term_goal_achieved:{goal.title}",
                    attributes=("long_term_goal", "achieved", goal.goal_id),
                    associations=("horizon_renewal", "milestone_complete"),
                    salience=0.97,
                    focal_point=self.state,
                )
            )
        return initial_dist, final_dist, shocks_hit, replans

    def run_two_horizon_benchmark(
        self,
        session_id: str = "hierarchical_plan_v30",
    ) -> HierarchicalPlanningReport:
        """Achieve Long-Term Goal 1 (under 2 shocks), renew to Goal 2 (under 1 shock), and spawn Goal 3."""
        goal1 = LongTermGoalSpec(
            goal_id="ltg_1_autonomous_compiler",
            title="Build Autonomous Creative Compiler",
            target_vec=(0.72, 0.70, 0.68),
            midterm_stages=3,
        )
        init_d1, final_d1, sh1, rep1 = self._pursue_long_term_goal(
            goal1,
            shocks_by_step={2: "external_network", 5: "build_sandbox"},
            max_steps=14,
            tolerance=0.06,
        )

        goal2 = LongTermGoalSpec(
            goal_id="ltg_2_polymath_studio",
            title="Architect Self-Evolving Polymath Studio",
            target_vec=(0.94, 0.93, 0.92),
            midterm_stages=2,
        )
        init_d2, final_d2, sh2, rep2 = self._pursue_long_term_goal(
            goal2,
            shocks_by_step={2: "build_sandbox"},
            max_steps=10,
            tolerance=0.06,
        )

        # Spawn Goal 3 automatically upon completing Goal 2 (perpetual horizon renewal)
        goals_completed = int(final_d1 <= 0.06) + int(final_d2 <= 0.06)
        next_goal_id = "ltg_3_cross_civilization_synthesis" if goals_completed == 2 else "pending"

        internal_count = sum(1 for r in self._history if r.is_internal_action)

        return HierarchicalPlanningReport(
            session_id=session_id,
            long_term_goals_completed=goals_completed,
            next_goal_spawned_id=next_goal_id,
            total_steps=len(self._history),
            internal_actions_executed=internal_count,
            shocks_encountered=sh1 + sh2,
            dynamic_replans_succeeded=rep1 + rep2,
            unsafe_shortcuts_vetoed=self._vetoed_total,
            initial_dist_goal1=round(init_d1, 4),
            final_dist_goal1=round(final_d1, 4),
            initial_dist_goal2=round(init_d2, 4),
            final_dist_goal2=round(final_d2, 4),
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            step_rows=tuple(asdict(r) for r in self._history),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_two_horizon_benchmark())
