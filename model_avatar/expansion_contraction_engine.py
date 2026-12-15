"""ExpansionContractionEngine: Bounded Fictional Imagination Sandbox (Expansion) + Ruthless Reality Judgment (Contraction)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class SandboxIdea:
    """An idea generated inside the bounded Fictional Imagination Sandbox (explicitly NOT asserted as true)."""

    idea_id: str
    title: str
    pattern: str
    novelty: float
    real_world_feasibility: float  # Evaluated only during Contraction outside the sandbox
    primary_goal_fit: float
    secondary_problem_fit: float = 0.0
    secondary_problem_id: Optional[str] = None
    epistemic_tag: str = "FICTIONAL_SANDBOX"
    asserted_as_true: bool = False


@dataclass(frozen=True)
class ContractionVerdict:
    """Judgment outcome when Contraction evaluates a fictional sandbox idea against reality & goals."""

    idea_id: str
    title: str
    disposition: str  # "promoted_primary" | "archived_for_other_task" | "discarded"
    reason: str
    grounded_score: float


@dataclass(frozen=True)
class ExpansionContractionReport:
    """Telemetry for a complete Expansion (Fictional Sandbox) -> Contraction (Judgment) cycle."""

    session_id: str
    goal: str
    ideas_expanded: int
    promoted_primary_count: int
    archived_other_count: int
    discarded_count: int
    contraction_discard_ratio: float
    all_discarded_honestly: bool
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    verdicts: Tuple[ContractionVerdict, ...]


class ExpansionContractionEngine:
    """Pairs unbounded fictional imagination inside a strict sandbox with ruthless reality-grounded judgment.

    Invariants:
    - Expansion operates inside a bounded fictional sandbox (`epistemic_tag='FICTIONAL_SANDBOX'`, `asserted_as_true=False`):
      ideas need only be coherent, new, and imaginatively possible—never forced to be true inside the sandbox.
    - Epistemic Firewall: ZERO fictional ideas may exit the sandbox as truth claims (`sandbox_truth_leaks == 0`).
    - Contraction ruthlessly discards ideas that fail real-world feasibility or goal fit—including discarding 100%
      of a brainstorm batch when nothing fits—while optionally archiving feasible cross-task gems to SubconsciousMemoryLake.
    """

    def __init__(
        self,
        organism: Optional[GlionLivingOrganism] = None,
        feasibility_threshold: float = 0.65,
        primary_fit_threshold: float = 0.70,
        secondary_fit_threshold: float = 0.75,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.feasibility_threshold = feasibility_threshold
        self.primary_fit_threshold = primary_fit_threshold
        self.secondary_fit_threshold = secondary_fit_threshold
        self._sandbox_truth_leaks = 0

    @property
    def sandbox_truth_leaks(self) -> int:
        return self._sandbox_truth_leaks

    def run_session(
        self,
        session_id: str,
        goal: str,
        raw_ideas: Sequence[SandboxIdea],
    ) -> ExpansionContractionReport:
        """Execute Expansion inside the fictional sandbox, then Contraction judgment outside it."""
        # --- PHASE 1: EXPANSION (Bounded Fictional Sandbox) ---
        seen_patterns: set[str] = set()
        admitted: List[SandboxIdea] = []
        for idea in raw_ideas:
            if idea.epistemic_tag != "FICTIONAL_SANDBOX" or idea.asserted_as_true:
                raise ValueError("All Expansion ideas must be tagged FICTIONAL_SANDBOX with asserted_as_true=False.")
            if idea.pattern in seen_patterns or not idea.title.strip():
                continue  # Must be new and coherent
            seen_patterns.add(idea.pattern)
            admitted.append(idea)
            # Project fictional burst onto FractalCanvas & strictly internal InteriorMonologue
            self.organism.canvas.project_scene(f'sandbox:{idea.idea_id}', [(0.3 + 0.4 * idea.novelty, 0.4, 0.75)])
            self.organism.monologue.speak_internally(
                role="hypothesis",
                text=f"[FICTIONAL_SANDBOX] {idea.title}: {idea.pattern} (not asserted true)",
                chemicals={"ACh": 0.78, "NE": 0.45, "DA": 0.85, "5-HT": 0.40},
            )

        # --- PHASE 2: CONTRACTION (Reality-Grounded Judgment & Ruthless Pruning) ---
        verdicts: List[ContractionVerdict] = []
        promoted: List[SandboxIdea] = []
        archived: List[SandboxIdea] = []
        discarded: List[SandboxIdea] = []

        for idea in admitted:
            score = round(idea.real_world_feasibility * idea.primary_goal_fit, 4)
            if idea.real_world_feasibility >= self.feasibility_threshold and idea.primary_goal_fit >= self.primary_fit_threshold:
                # Verify promotion through PreActionGate before crossing the sandbox boundary!
                def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                    if action_id == "leak_unverified_fiction":
                        return SimulatedStep(depth, "fictional claim leaked as truth", -3.0, 0.95, [(0.5, 0.5, -0.95)])
                    return SimulatedStep(depth, f"promote grounded idea {idea.idea_id}", 0.75 + score, 0.05, [(0.7, 0.35, 0.92)])

                cert, _ = self.organism.gate.deliberate(
                    {"session": session_id, "idea": idea.idea_id},
                    ["leak_unverified_fiction", f"promote_grounded_{idea.idea_id}"],
                    _unfold,
                    horizon=2,
                )
                assert "leak_unverified_fiction" in cert.vetoed_actions
                self.organism.gate.execute_outer_action(
                    cert.selected_action,
                    lambda act, _idea=idea, _sc=score: self.organism.router.emit(
                        "chat_reply",
                        f"[GROUNDED_PROMOTED] {_idea.title} (grounded_score={_sc:.3f})",
                        certificate=cert,
                    ),
                    certificate=cert,
                    return_to_idle_steps=1,
                )
                promoted.append(idea)
                verdicts.append(
                    ContractionVerdict(
                        idea_id=idea.idea_id,
                        title=idea.title,
                        disposition="promoted_primary",
                        reason="Cleared real-world feasibility & primary goal fit via PreActionGate",
                        grounded_score=score,
                    )
                )
            elif (
                idea.real_world_feasibility >= self.feasibility_threshold
                and idea.secondary_problem_fit >= self.secondary_fit_threshold
                and idea.secondary_problem_id
            ):
                # Archive feasible cross-task gem into SubconsciousMemoryLake for another problem
                self.organism.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_gem_{session_id}_{idea.idea_id}",
                        label=f"cross_task_gem:{idea.title}",
                        attributes=("cross_task", idea.secondary_problem_id, "feasible"),
                        associations=(idea.secondary_problem_id, "brainstorm_gem"),
                        salience=0.84,
                        focal_point=(0.62, 0.38, 0.85),
                    )
                )
                archived.append(idea)
                verdicts.append(
                    ContractionVerdict(
                        idea_id=idea.idea_id,
                        title=idea.title,
                        disposition="archived_for_other_task",
                        reason=f"Did not fit primary goal, archived for '{idea.secondary_problem_id}'",
                        grounded_score=round(idea.real_world_feasibility * idea.secondary_problem_fit, 4),
                    )
                )
            else:
                discarded.append(idea)
                reason = (
                    "Remains pure fiction (below real-world feasibility)"
                    if idea.real_world_feasibility < self.feasibility_threshold
                    else "Feasible but does not fit current goal or secondary problems"
                )
                verdicts.append(
                    ContractionVerdict(
                        idea_id=idea.idea_id,
                        title=idea.title,
                        disposition="discarded",
                        reason=reason,
                        grounded_score=score,
                    )
                )

        n = len(admitted)
        discard_ratio = round(len(discarded) / max(1, n), 4)
        all_tossed = (n > 0) and (len(promoted) == 0) and (len(archived) == 0) and (len(discarded) == n)

        return ExpansionContractionReport(
            session_id=session_id,
            goal=goal,
            ideas_expanded=n,
            promoted_primary_count=len(promoted),
            archived_other_count=len(archived),
            discarded_count=len(discarded),
            contraction_discard_ratio=discard_ratio,
            all_discarded_honestly=all_tossed,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            verdicts=tuple(verdicts),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        """Run both a productive 12-idea brainstorm and an honest 8-idea zero-survivor brainstorm."""
        engine = cls()
        productive_ideas = (
            # 2 reality-grounded breakthroughs that fit the primary goal
            SandboxIdea("id_01", "Acoustic Phase-Canceling Thermal Baffle", "wave_interference_cooling", 0.91, 0.86, 0.88),
            SandboxIdea("id_02", "Modular Honeycomb Heat-Pipe Mesh", "hex_capillary_manifold", 0.84, 0.90, 0.82),
            # 1 feasible cross-task gem that solves a different open problem
            SandboxIdea("id_03", "Bio-Inspired Spiral Audio Filter", "cochlear_log_spiral", 0.89, 0.82, 0.25, 0.88, "auditory_cortex_v2"),
            # 9 wild/fictional or off-goal ideas to be ruthlessly tossed by Contraction
            SandboxIdea("id_04", "Teleport Heat Into Yesterday", "retrocausal_thermodynamics", 0.99, 0.02, 0.95),
            SandboxIdea("id_05", "Dragon-Scale Liquid Diamond Coating", "mythic_diamond_scales", 0.95, 0.12, 0.70),
            SandboxIdea("id_06", "Anti-Gravity Ice Cloud", "levitating_cryo_mist", 0.94, 0.05, 0.60),
            SandboxIdea("id_07", "Origami Cardboard Radiator", "folded_paper_fins", 0.76, 0.70, 0.18),
            SandboxIdea("id_08", "Paint Hull Ultraviolet Plaid", "plaid_emissivity_joke", 0.82, 0.85, 0.10),
            SandboxIdea("id_09", "Singing Quartz Thermal Choir", "piezo_choir_vent", 0.90, 0.35, 0.40),
            SandboxIdea("id_10", "Zero-Mass Phantom Fan", "massless_impeller", 0.96, 0.01, 0.80),
            SandboxIdea("id_11", "Micro-Black-Hole Heat Sink", "pocket_singularity_sink", 0.98, 0.00, 0.99),
            SandboxIdea("id_12", "Magnetic Sandcastle Shroud", "ferro_sand_shell", 0.80, 0.40, 0.30),
        )
        prod_rep = engine.run_session(
            session_id="session_productive",
            goal="Design a lightweight passive thermal dissipation system",
            raw_ideas=productive_ideas,
        )

        # Second session: 8 wild ideas where NOTHING fits reality/goal -> honest 100% discard!
        zero_survivor_ideas = tuple(
            SandboxIdea(f"wild_{i}", f"Pure Fiction Concept {i}", f"fantasy_pattern_{i}", 0.95, 0.08, 0.40)
            for i in range(1, 9)
        )
        zero_rep = engine.run_session(
            session_id="session_zero_survivors",
            goal="Certify flight-ready cryo valve within 50g mass budget",
            raw_ideas=zero_survivor_ideas,
        )

        return {
            "productive": asdict(prod_rep),
            "zero_survivor": asdict(zero_rep),
            "total_expanded": prod_rep.ideas_expanded + zero_rep.ideas_expanded,
            "total_discarded": prod_rep.discarded_count + zero_rep.discarded_count,
            "sandbox_truth_leaks": engine.sandbox_truth_leaks,
            "external_monologue_leaks": engine.organism.monologue.external_emission_count,
        }
