"""Strict interior-before-exterior executive gate requiring mental simulation before outer action."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

from inner_theater.fractal_canvas import FractalCanvas
from inner_theater.interior_monologue import InteriorMonologue
from inner_theater.mental_simulator import MentalSimulator, SimulatedBranch, UnfoldmentRule


@dataclass(frozen=True)
class DeliberationCertificate:
    """Verifiable proof that internal simulation preceded an exterior action."""

    selected_action: str
    branches_simulated: int
    vetoed_actions: Tuple[str, ...]
    expected_utility: float
    sim_completed_ns: int
    monologue_utterances: int
    canvas_steps: int


class PreActionGate:
    """Enforces that interior processing strictly precedes exterior action.

    Any attempt to execute an outer action without a valid DeliberationCertificate
    from the internal simulator is rejected. After execution, attention decays
    so the internal canvas returns to its idle fractal tapestry.
    """

    def __init__(
        self,
        canvas: Optional[FractalCanvas] = None,
        monologue: Optional[InteriorMonologue] = None,
        simulator: Optional[MentalSimulator] = None,
    ) -> None:
        self.canvas = canvas if canvas is not None else FractalCanvas()
        self.monologue = monologue if monologue is not None else InteriorMonologue()
        self.simulator = (
            simulator
            if simulator is not None
            else MentalSimulator(self.canvas, self.monologue)
        )
        self._issued_certificates: List[DeliberationCertificate] = []
        self._blocked_impulses: int = 0
        self._executed_log: List[Dict[str, object]] = []

    @property
    def blocked_impulses(self) -> int:
        return self._blocked_impulses

    @property
    def executed_log(self) -> List[Dict[str, object]]:
        return list(self._executed_log)

    def deliberate(
        self,
        world_state: Dict[str, object],
        candidate_actions: List[str],
        unfold_rule: UnfoldmentRule,
        horizon: int = 3,
    ) -> Tuple[DeliberationCertificate, List[SimulatedBranch]]:
        """Run inner simulation + monologue critique and issue a pre-action certificate."""
        branches = self.simulator.simulate_candidates(
            world_state=world_state,
            candidate_actions=candidate_actions,
            unfold_rule=unfold_rule,
            horizon=horizon,
        )

        safe_branches = [b for b in branches if not b.vetoed]
        vetoed = tuple(b.action_id for b in branches if b.vetoed)

        if safe_branches:
            best = max(safe_branches, key=lambda b: b.expected_utility)
        else:
            # If every branch tripped the risk threshold, choose the lowest-risk fallback
            best = min(branches, key=lambda b: (b.peak_risk, -b.expected_utility))

        self.monologue.speak_internally(
            role="verdict",
            text=(
                f"Selecting '{best.action_id}' (utility={best.expected_utility:.3f}, "
                f"vetoed={list(vetoed)}). Ready for exterior action."
            ),
            chemicals={"ACh": 0.75, "NE": 0.35, "DA": 0.80, "5-HT": 0.75},
        )

        cert = DeliberationCertificate(
            selected_action=best.action_id,
            branches_simulated=len(branches),
            vetoed_actions=vetoed,
            expected_utility=best.expected_utility,
            sim_completed_ns=time.perf_counter_ns(),
            monologue_utterances=len(self.monologue.utterances),
            canvas_steps=self.canvas.step_count,
        )
        self._issued_certificates.append(cert)
        return cert, branches

    def execute_outer_action(
        self,
        action_id: str,
        executor: Callable[[str], object],
        certificate: Optional[DeliberationCertificate],
        return_to_idle_steps: int = 2,
    ) -> object:
        """Execute an exterior action ONLY if preceded by a matching DeliberationCertificate."""
        if certificate is None or certificate not in self._issued_certificates:
            self._blocked_impulses += 1
            raise PermissionError(
                f"Blocked unsimulated impulsive action '{action_id}': "
                "interior simulation must precede exterior action."
            )
        if certificate.selected_action != action_id:
            self._blocked_impulses += 1
            raise PermissionError(
                f"Action '{action_id}' does not match deliberated verdict "
                f"'{certificate.selected_action}'."
            )

        exec_ns = time.perf_counter_ns()
        if exec_ns < certificate.sim_completed_ns:
            raise RuntimeError("Temporal invariant violated: action preceded simulation.")

        result = executor(action_id)
        self._executed_log.append(
            {
                "action_id": action_id,
                "sim_completed_ns": certificate.sim_completed_ns,
                "executed_at_ns": exec_ns,
                "vetoed_actions": list(certificate.vetoed_actions),
                "expected_utility": certificate.expected_utility,
            }
        )

        # Relax attention so the internal screen dissolves back into the idle fractal tapestry
        for _ in range(max(0, return_to_idle_steps)):
            self.canvas.step_idle(dt=0.45, decay_attention=0.65)
        return result
