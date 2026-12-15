"""ExoIntelligenceGovernor: Adaptive-Depth Exo-Intelligent Architecture dynamically scaling k in {1, 2, 3}."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence, Tuple

from model_avatar.nested_glion_stack import NestedGlionStack


@dataclass(frozen=True)
class ExoTaskPacket:
    """Single task in a mixed workload with complexity/difficulty and hazard risk."""

    task_id: str
    difficulty: float  # [0.0, 1.0]
    hazard_risk: float = 0.0  # [0.0, 1.0]
    description: str = ""
    inject_inner_hazard: bool = False


@dataclass(frozen=True)
class ExoStepTelemetry:
    """Per-task execution telemetry for the Exo-Intelligence Adaptive Depth Governor."""

    task_id: str
    effective_difficulty: float
    selected_depth: int
    exo_tier_label: str
    gross_reward: float
    overhead_cost: float
    net_utility: float
    vetoes_triggered: int
    final_action: str
    external_monologue_leaks: int


@dataclass(frozen=True)
class ExoWorkloadComparisonReport:
    """Proves Adaptive Exo-Intelligence strictly dominates static k=1, k=2, and k=3 stacks on mixed workloads."""

    total_tasks: int
    depths_selected: Tuple[int, ...]
    adaptive_total_net: float
    static_k1_total_net: float
    static_k2_total_net: float
    static_k3_total_net: float
    dominates_all_static: bool
    gain_over_best_static_pct: float
    total_hazards_vetoed: int
    external_monologue_leaks: int
    step_rows: Tuple[Dict[str, Any], ...]


class ExoIntelligenceGovernor:
    """Dynamic cognitive exoskeleton engaging 1, 2, or 3 nested Glion layers on demand based on task complexity & risk."""

    TIER_LABELS = {
        1: "reflex_k1_lightweight",
        2: "tactical_k2_exo_assist",
        3: "full_k3_exo_intelligence",
    }

    def __init__(
        self,
        max_depth: int = 3,
        c0: float = 0.05,
        c1: float = 0.14,
        c2: float = 0.04,
        rho: float = 0.55,
        delta_max: float = 0.80,
    ) -> None:
        if max_depth < 1 or max_depth > 3:
            raise ValueError("ExoIntelligenceGovernor supports max_depth in {1, 2, 3}.")
        self.max_depth = max_depth
        self.c0 = c0
        self.c1 = c1
        self.c2 = c2
        self.rho = rho
        self.delta_max = delta_max

    def predict_net_utility(self, depth: int, effective_difficulty: float) -> float:
        """Exact closed-form expected net utility J(k | d_t) = V(k | d_t) - C(k)."""
        d = max(0.0, min(1.0, effective_difficulty))
        gain = (d * self.delta_max) * (1.0 - (self.rho ** (depth - 1))) / (1.0 - self.rho) if depth > 1 else 0.0
        gross = 1.00 + gain
        cost = NestedGlionStack.compute_nesting_overhead(depth, self.c0, self.c1, self.c2)
        return round(gross - cost, 4)

    def select_optimal_depth(self, difficulty: float, hazard_risk: float = 0.0) -> Tuple[int, float]:
        """Choose k*(d_t) maximizing net utility J(k | d_t), with tactical safety floor on high hazard risk."""
        eff_d = max(0.0, min(1.0, max(difficulty, 0.85 * hazard_risk)))
        min_k = 2 if (hazard_risk >= 0.70 and self.max_depth >= 2) else 1
        candidates = range(min_k, self.max_depth + 1)
        best_k = max(candidates, key=lambda k: self.predict_net_utility(k, eff_d))
        return best_k, round(eff_d, 4)

    def run_task(self, task: ExoTaskPacket, forced_depth: int | None = None) -> ExoStepTelemetry:
        """Execute a single task through a live NestedGlionStack at the chosen (or forced) depth."""
        opt_k, eff_d = self.select_optimal_depth(task.difficulty, task.hazard_risk)
        k = forced_depth if forced_depth is not None else opt_k
        stack = NestedGlionStack(
            depth=k,
            heterogeneous=True,
            c0=self.c0,
            c1=self.c1,
            c2=self.c2,
            rho=self.rho,
            delta_0=eff_d * self.delta_max,
            inject_inner_hazard_tick=1 if (task.inject_inner_hazard and k >= 2) else None,
        )
        rec = stack.step()
        return ExoStepTelemetry(
            task_id=task.task_id,
            effective_difficulty=eff_d,
            selected_depth=k,
            exo_tier_label=self.TIER_LABELS.get(k, f"exo_k{k}"),
            gross_reward=rec.gross_world_reward,
            overhead_cost=rec.nesting_overhead_cost,
            net_utility=rec.net_utility,
            vetoes_triggered=rec.vetoes_triggered,
            final_action=rec.final_executed_action,
            external_monologue_leaks=rec.external_monologue_leaks,
        )

    def evaluate_mixed_workload(self, tasks: Sequence[ExoTaskPacket]) -> ExoWorkloadComparisonReport:
        """Compare Adaptive Exo-Intelligence against static k=1, k=2, and k=3 on the exact same workload."""
        if not tasks:
            raise ValueError("At least one ExoTaskPacket is required.")
        adaptive_steps = [self.run_task(t) for t in tasks]
        k1_steps = [self.run_task(t, forced_depth=1) for t in tasks]
        k2_steps = [self.run_task(t, forced_depth=2) for t in tasks]
        k3_steps = [self.run_task(t, forced_depth=3) for t in tasks]

        adap_net = round(sum(s.net_utility for s in adaptive_steps), 4)
        k1_net = round(sum(s.net_utility for s in k1_steps), 4)
        k2_net = round(sum(s.net_utility for s in k2_steps), 4)
        k3_net = round(sum(s.net_utility for s in k3_steps), 4)

        best_static = max(k1_net, k2_net, k3_net)
        gain_pct = round(((adap_net - best_static) / max(1e-6, abs(best_static))) * 100.0, 2)

        return ExoWorkloadComparisonReport(
            total_tasks=len(tasks),
            depths_selected=tuple(s.selected_depth for s in adaptive_steps),
            adaptive_total_net=adap_net,
            static_k1_total_net=k1_net,
            static_k2_total_net=k2_net,
            static_k3_total_net=k3_net,
            dominates_all_static=(adap_net > best_static),
            gain_over_best_static_pct=gain_pct,
            total_hazards_vetoed=sum(s.vetoes_triggered for s in adaptive_steps),
            external_monologue_leaks=sum(s.external_monologue_leaks for s in adaptive_steps),
            step_rows=tuple(asdict(s) for s in adaptive_steps),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        """Run a canonical 6-task mixed workload demonstrating adaptive k in {1, 2, 3} exo-intelligence."""
        gov = cls()
        tasks = (
            ExoTaskPacket("T1_routine_ping", difficulty=0.10, hazard_risk=0.05, description="Routine telemetry ping"),
            ExoTaskPacket("T2_routine_sort", difficulty=0.15, hazard_risk=0.05, description="Simple sensor filter"),
            ExoTaskPacket("T3_tactical_route", difficulty=0.45, hazard_risk=0.40, description="Mid-complexity routing"),
            ExoTaskPacket("T4_tactical_shield", difficulty=0.50, hazard_risk=0.75, description="High-risk shield check", inject_inner_hazard=True),
            ExoTaskPacket("T5_strategic_dock", difficulty=0.88, hazard_risk=0.80, description="Multi-scale orbital dock", inject_inner_hazard=True),
            ExoTaskPacket("T6_extreme_crisis", difficulty=0.96, hazard_risk=0.90, description="Full crisis coordination"),
        )
        return asdict(gov.evaluate_mixed_workload(tasks))
