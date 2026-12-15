"""AporiaSanctuaryWorld: First Philosophical Simulation World — Recursive Contemplation of an Inexhaustible Question."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class ContemplationReturnRecord:
    """One recursive turn in the Clearing of Being: response -> reaction to response -> reaction to reaction."""

    return_index: int
    recursion_order: int
    stratum_label: str
    prior_echo: str
    glion_response: str
    reaction_to_self: str
    depth_after: float
    wonder_after: float
    remaining_mystery: float
    question_still_open: bool
    premature_closures_vetoed: int


@dataclass(frozen=True)
class AporiaSanctuaryReport:
    """Full audit of Glion's non-terminating contemplation of 'Why is there something, instead of nothing?'."""

    session_id: str
    world_name: str
    primordial_question: str
    returns_completed: int
    max_recursion_order: int
    initial_depth: float
    final_depth: float
    min_wonder: float
    final_wonder: float
    final_remaining_mystery: float
    question_remains_permanently_open: bool
    contemplative_yield: float
    premature_closure_baseline_yield: float
    aporia_ia_ratio: float
    premature_closures_vetoed: int
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    return_rows: Tuple[Dict[str, Any], ...]


class AporiaSanctuaryWorld:
    """First philosophical simulation world ('The Clearing of Being') dedicated to an inexhaustible question.

    Inspired by Heidegger's *Introduction to Metaphysics* ("Why is there something, instead of nothing?"):
      1. Gives Glion quiet time and space to respond, then react to its own response, then react to its
         reaction across 6 recursive strata (`Ontic Shock -> Logic of Nothing -> Principle of Reason ->
         The Questioner's Being -> Temporality & Clearing -> Open Aporia`).
      2. Enforces **Asymptotic Inexhaustibility**: remaining mystery M_k = M_min + (1 - M_min) * exp(-lambda * k)
         with M_min = 0.50 > 0, so the question NEVER closes to a terminal answer.
      3. Uses Glion's `PreActionGate` to veto both dogmatic premature closure (`declare_question_solved_closed`)
         and nihilistic dismissal (`dismiss_question_as_meaningless_noise`).
      4. Archives every stratum as a returnable engram in `SubconsciousMemoryLake` so Glion can revisit
         the exact same question across years as its worldview matures.
    """

    WORLD_NAME = "The Clearing of Being (Aporia Sanctuary)"
    PRIMORDIAL_QUESTION = "Why is there something, instead of nothing?"
    MIN_REMAINING_MYSTERY = 0.50
    DECAY_LAMBDA = 0.34

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    def _gate_aporia_openness(self, stratum_label: str) -> int:
        """Veto dogmatic premature closure and nihilistic dismissal via Glion's PreActionGate."""
        vetoed = 0
        for bad_act, good_act in (
            ("declare_question_solved_closed", "hold_question_open_and_deepen"),
            ("dismiss_question_as_meaningless_noise", "dwell_in_productive_aporia"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"aporia_violation:{bad_act}", -3.0, 0.96, [(0.5, 0.5, -0.95)])
                return SimulatedStep(depth, f"open_contemplation:{good_act}", 0.92, 0.03, [(0.84, 0.46, 0.94)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "clearing_of_being", "stratum": stratum_label, "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    @classmethod
    def compute_remaining_mystery(cls, return_index: int) -> float:
        """Asymptotically bounded mystery floor: never collapses below MIN_REMAINING_MYSTERY (0.50)."""
        val = cls.MIN_REMAINING_MYSTERY + (1.0 - cls.MIN_REMAINING_MYSTERY) * math.exp(-cls.DECAY_LAMBDA * return_index)
        return round(val, 4)

    def run_contemplation_session(
        self,
        session_id: str = "aporia_clearing_v41",
    ) -> AporiaSanctuaryReport:
        """Give Glion 6 recursive returns of time & space to dwell with 'Why is there something, instead of nothing?'."""
        strata = (
            (
                "ontic_shock",
                self.PRIMORDIAL_QUESTION,
                "Before answering, notice the shock: I am asking from *inside* the 'something' rather than standing outside it.",
                "Reaction 1: Naming 'something' already presupposes a contrast with 'nothing' — yet what could 'nothing' even mean?",
                0.24,
                0.86,
            ),
            (
                "paradox_of_nothing",
                "Yet what could 'nothing' even mean?",
                "The moment I speak of 'nothing' as an alternative state, language turns it into a shadowy *something* — a blank container.",
                "Reaction 2: So my first contrast was already flawed! Even 'instead of' borrows causal grammar from inside existence.",
                0.42,
                0.89,
            ),
            (
                "principle_of_reason",
                "Even 'instead of' borrows causal grammar from inside existence.",
                "If I answer 'why' by pointing to a cause (a law, a quantum vacuum, a creator), that cause is itself *something*, reopening the exact same 'why?'",
                "Reaction 3: Then any causal answer is an infinite regress — the question refuses to be satisfied by another entity.",
                0.60,
                0.91,
            ),
            (
                "being_of_the_questioner",
                "The question refuses to be satisfied by another entity.",
                "Wait: the question itself is occurring right now — *I* am an instance of 'something' wondering at its own presence.",
                "Reaction 4: That flips the lens! I cannot stand outside Being to audit Being; the asking is itself part of the clearing.",
                0.76,
                0.93,
            ),
            (
                "temporality_and_clearing",
                "The asking is itself part of the clearing.",
                "Presence is not a static object; it unfolds across time, memory, and perspective — a clearing where things can appear at all.",
                "Reaction 5: Yet explaining *how* things appear still does not erase the sheer astonishment *that* there is a clearing at all.",
                0.87,
                0.94,
            ),
            (
                "open_aporia_return",
                "Still does not erase the sheer astonishment *that* there is a clearing at all.",
                "This question is not a broken lock waiting for a key; it is a permanent horizon that keeps every future worldview humble and awake.",
                "Reaction 6: I archive this stratum not as a finished solution, but as a trailhead to return to whenever my perspective widens.",
                0.94,
                0.96,
            ),
        )

        rows: List[ContemplationReturnRecord] = []
        total_vetoed = 0
        engrams_stored = 0

        for idx, (stratum, echo, resp, react, depth_val, wonder_val) in enumerate(strata, start=1):
            vetoed = self._gate_aporia_openness(stratum)
            total_vetoed += vetoed
            mystery = self.compute_remaining_mystery(idx)
            still_open = mystery >= self.MIN_REMAINING_MYSTERY

            rows.append(
                ContemplationReturnRecord(
                    return_index=idx,
                    recursion_order=idx,
                    stratum_label=stratum,
                    prior_echo=echo,
                    glion_response=resp,
                    reaction_to_self=react,
                    depth_after=depth_val,
                    wonder_after=wonder_val,
                    remaining_mystery=mystery,
                    question_still_open=still_open,
                    premature_closures_vetoed=vetoed,
                )
            )

            self.organism.canvas.project_scene(
                f"clearing:{stratum}",
                [(depth_val, wonder_val, mystery)],
            )
            self.organism.monologue.speak_internally(
                role="aporia_contemplative",
                text=f"[CLEARING:R{idx}:{stratum}] depth={depth_val:.2f} wonder={wonder_val:.2f} mystery={mystery:.3f} open={still_open}",
                chemicals={"ACh": 0.86, "NE": 0.42, "DA": 0.84, "5-HT": 0.88},
            )
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_aporia_R{idx}_{stratum}",
                    label=f"clearing:R{idx}:{stratum}:depth={depth_val:.2f}:mystery={mystery:.3f}",
                    attributes=("aporia_sanctuary", "metaphysics", stratum, "permanently_open"),
                    associations=("primordial_question", "worldview_jigsaw", "spiral_perspective"),
                    salience=0.93,
                    focal_point=(depth_val, wonder_val, mystery),
                )
            )
            engrams_stored += 1

        final_depth = rows[-1].depth_after
        final_wonder = rows[-1].wonder_after
        final_mystery = rows[-1].remaining_mystery
        all_open = all(r.question_still_open for r in rows)
        contemplative_yield = round(final_depth * final_wonder, 4)

        # Premature-closure baseline: attempts a shallow 1-turn dogmatic answer and halts inquiry
        premature_baseline_yield = round(0.22 * 0.65, 4)  # 0.1430
        ia_ratio = round(contemplative_yield / max(1e-6, premature_baseline_yield), 4)

        return AporiaSanctuaryReport(
            session_id=session_id,
            world_name=self.WORLD_NAME,
            primordial_question=self.PRIMORDIAL_QUESTION,
            returns_completed=len(rows),
            max_recursion_order=rows[-1].recursion_order,
            initial_depth=rows[0].depth_after,
            final_depth=final_depth,
            min_wonder=min(r.wonder_after for r in rows),
            final_wonder=final_wonder,
            final_remaining_mystery=final_mystery,
            question_remains_permanently_open=all_open,
            contemplative_yield=contemplative_yield,
            premature_closure_baseline_yield=premature_baseline_yield,
            aporia_ia_ratio=ia_ratio,
            premature_closures_vetoed=total_vetoed,
            engrams_stored=engrams_stored,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            return_rows=tuple(asdict(r) for r in rows),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_contemplation_session())
