"""Fast multi-branch mental scenario simulator coupled to FractalCanvas and InteriorMonologue."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Tuple

from inner_theater.fractal_canvas import FractalCanvas
from inner_theater.interior_monologue import InteriorMonologue


@dataclass(frozen=True)
class SimulatedStep:
    """One logical unfoldment step inside a mental simulation."""

    depth: int
    state_summary: str
    predicted_reward: float
    predicted_risk: float
    focal_points: List[Tuple[float, float, float]]


@dataclass(frozen=True)
class SimulatedBranch:
    """Complete mental rollout for a single candidate outer action."""

    action_id: str
    steps: List[SimulatedStep]
    expected_utility: float
    peak_risk: float
    vetoed: bool
    veto_reason: str = ""
    canvas_goal_energy: float = 0.0
    canvas_hazard_energy: float = 0.0
    completed_at_ns: int = field(default_factory=time.perf_counter_ns)


# Signature for domain unfoldment rule: (world_state, action_id, depth) -> SimulatedStep
UnfoldmentRule = Callable[[Dict[str, object], str, int], SimulatedStep]


class MentalSimulator:
    """Runs fast internal scenario rollouts before any exterior decision.

    For each candidate action, unfolds D logical steps, projects each step onto
    the internal FractalCanvas, narrates hypotheses/hazards/vetoes into the
    InteriorMonologue, and scores risk-adjusted discounted utility.
    """

    def __init__(
        self,
        canvas: FractalCanvas,
        monologue: InteriorMonologue,
        gamma: float = 0.90,
        risk_aversion: float = 2.5,
        risk_veto_threshold: float = 0.65,
        sim_step_cost: float = 0.03,
    ) -> None:
        self.canvas = canvas
        self.monologue = monologue
        self.gamma = gamma
        self.risk_aversion = risk_aversion
        self.risk_veto_threshold = risk_veto_threshold
        self.sim_step_cost = sim_step_cost

    def simulate_candidates(
        self,
        world_state: Dict[str, object],
        candidate_actions: List[str],
        unfold_rule: UnfoldmentRule,
        horizon: int = 3,
    ) -> List[SimulatedBranch]:
        """Mentally play out each candidate action over `horizon` logical steps."""
        if not candidate_actions:
            raise ValueError("At least one candidate action is required for mental simulation.")

        self.monologue.speak_internally(
            role="hypothesis",
            text=f"Pausing before action to simulate {len(candidate_actions)} scenarios over {horizon} steps.",
            chemicals={"ACh": 0.85, "NE": 0.55, "DA": 0.50, "5-HT": 0.65},
        )

        branches: List[SimulatedBranch] = []
        for action_id in candidate_actions:
            steps: List[SimulatedStep] = []
            utility = 0.0
            peak_risk = 0.0
            vetoed = False
            veto_reason = ""

            self.monologue.speak_internally(
                role="rehearsal",
                text=f"Imagining branch '{action_id}'...",
                chemicals={"ACh": 0.85, "NE": 0.50, "DA": 0.55, "5-HT": 0.55},
            )

            for d in range(1, horizon + 1):
                step = unfold_rule(world_state, action_id, d)
                steps.append(step)

                # Project unfolding mental scene onto the internal screen
                self.canvas.project_scene(
                    label=f"sim:{action_id}@step{d}",
                    focal_points=step.focal_points,
                    attention=0.88,
                    dt=0.10,
                )

                discounted = (self.gamma ** (d - 1)) * (
                    step.predicted_reward - self.risk_aversion * step.predicted_risk
                )
                utility += discounted - self.sim_step_cost
                peak_risk = max(peak_risk, step.predicted_risk)

                if step.predicted_risk > self.risk_veto_threshold and not vetoed:
                    vetoed = True
                    veto_reason = (
                        f"step {d} hazard ({step.predicted_risk:.2f} > {self.risk_veto_threshold:.2f}): "
                        f"{step.state_summary}"
                    )
                    # Mark hazard directly on the internal projection screen
                    self.canvas.edit_motif(
                        norm_x=0.5,
                        norm_y=0.5,
                        delta_polarity=-0.75,
                        radius=0.22,
                        edit_label=f"veto:{action_id}@step{d}",
                    )
                    self.monologue.speak_internally(
                        role="veto",
                        text=f"Vetoing '{action_id}' internally: {veto_reason}",
                        chemicals={"ACh": 0.90, "NE": 0.85, "DA": 0.15, "5-HT": 0.92},
                    )
                    break

            if not vetoed:
                self.monologue.speak_internally(
                    role="critique",
                    text=(
                        f"Branch '{action_id}' stays safe (peak_risk={peak_risk:.2f}, "
                        f"utility={utility:.3f})."
                    ),
                    chemicals={"ACh": 0.80, "NE": 0.40, "DA": min(1.0, max(0.1, 0.5 + utility * 0.2)), "5-HT": 0.70},
                )

            branches.append(
                SimulatedBranch(
                    action_id=action_id,
                    steps=steps,
                    expected_utility=round(utility, 4),
                    peak_risk=round(peak_risk, 4),
                    vetoed=vetoed,
                    veto_reason=veto_reason,
                    canvas_goal_energy=round(self.canvas.goal_energy(), 4),
                    canvas_hazard_energy=round(self.canvas.hazard_energy(), 4),
                )
            )

        return branches
