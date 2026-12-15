"""TheoryPracticeMasteryLoop: Alternating Theory <-> Practice Oscillation, Draft-Edit-Rewrite & Varied Constrained Forms."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class CreativeFormSpec:
    """Formal creative constraint specification (e.g., poetic forms of escalating complexity)."""

    form_id: str
    display_name: str
    complexity: float  # (0.0, 1.0]
    constraints: Tuple[str, ...]
    theory_topic: str


@dataclass(frozen=True)
class DraftRevisionTrace:
    """Single pass inside a Draft -> Critique/Edit -> Rewrite creative refinement cycle."""

    pass_index: int
    constraint_fidelity: float
    critique_note: str
    passed_constraints: bool


@dataclass(frozen=True)
class MasteryCycleRecord:
    """Telemetry for one Theory or Practice cycle in the Mastery Loop."""

    cycle: int
    phase: str  # "theory" | "practice"
    form_id: str
    complexity: float
    revision_passes: int
    initial_draft_fidelity: float
    final_fidelity: float
    theory_level_after: float
    practice_level_after: float
    mastery_after: float
    external_monologue_leaks: int


@dataclass(frozen=True)
class TheoryPracticeAuditReport:
    """Comparative audit proving alternating Theory <-> Practice strictly dominates pure theory or pure practice."""

    total_cycles: int
    theory_cycles: int
    practice_cycles: int
    alternations: int
    unique_forms_practiced: Tuple[str, ...]
    complexity_escalated: bool
    total_rewrites_performed: int
    mean_draft_to_rewrite_gain: float
    alternating_final_mastery: float
    theory_only_final_mastery: float
    practice_only_final_mastery: float
    dominates_unbalanced: bool
    external_monologue_leaks: int
    cycle_rows: Tuple[Dict[str, Any], ...]


class TheoryPracticeMasteryLoop:
    """Emergent Theory <-> Practice mastery engine with Draft-Edit-Rewrite refinement and constrained-form variety.

    Mathematical core:
    - Cobb-Douglas Mastery: M(t) = sqrt(T_t * P_t), where T_t is theoretical schema and P_t is embodied craft.
    - Marginal returns naturally induce Theory <-> Practice oscillation (when T > P, practice has higher gradient;
      when P > T, returning to exemplars & theory has higher gradient).
    - Practice runs an iterative Draft -> InteriorMonologue Critique -> Rewrite loop until formal constraints pass.
    - Self-designed challenges escalate in complexity while rewarding form variety (avoiding comfortable repetition).
    """

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.theory_level: float = 1.0
        self.practice_level: float = 1.0
        self._forms: List[CreativeFormSpec] = list(self.default_poetic_forms())
        self._form_usage: Dict[str, int] = {f.form_id: 0 for f in self._forms}
        self._theory_studied: Dict[str, int] = {f.form_id: 0 for f in self._forms}
        self._history: List[MasteryCycleRecord] = []
        self._last_practice_complexity: float = 0.0

    @staticmethod
    def default_poetic_forms() -> Tuple[CreativeFormSpec, ...]:
        """Six poetic forms spanning escalating structural constraints and variety."""
        return (
            CreativeFormSpec(
                form_id="haiku_5_7_5",
                display_name="Haiku (5-7-5)",
                complexity=0.30,
                constraints=("syllable_5_7_5", "concrete_image", "kireji_turn"),
                theory_topic="Basho & Buson imagistic compression",
            ),
            CreativeFormSpec(
                form_id="rhymed_couplet",
                display_name="Heroic Couplet",
                complexity=0.45,
                constraints=("iambic_pentameter", "aa_rhyme", "epigrammatic_closure"),
                theory_topic="Pope & Dryden antithetical balance",
            ),
            CreativeFormSpec(
                form_id="terza_rima",
                display_name="Terza Rima",
                complexity=0.60,
                constraints=("aba_bcb_interlock", "forward_momentum", "meter_consistency"),
                theory_topic="Dante & Shelley interlocking tercet architecture",
            ),
            CreativeFormSpec(
                form_id="shakespearean_sonnet",
                display_name="Shakespearean Sonnet",
                complexity=0.75,
                constraints=("14_lines", "abab_cdcd_efef_gg", "volta_at_line_9", "iambic_meter"),
                theory_topic="Sonnet dialectic & volta rhetoric",
            ),
            CreativeFormSpec(
                form_id="villanelle_refrain",
                display_name="Villanelle",
                complexity=0.88,
                constraints=("19_lines", "two_alternating_refrains", "two_rhyme_sounds", "semantic_shift_on_refrain"),
                theory_topic="Bishop & Thomas obsessive refrain transformation",
            ),
            CreativeFormSpec(
                form_id="sestina_permutation",
                display_name="Sestina",
                complexity=0.96,
                constraints=("39_lines", "6_end_word_spiral_615243", "envoi_all_6_words", "narrative_cohesion"),
                theory_topic="Arnaut Daniel & Elizabeth Bishop lexical permutation",
            ),
        )

    @property
    def mastery(self) -> float:
        return round(math.sqrt(self.theory_level * self.practice_level), 4)

    def _choose_phase(self, forced_phase: Optional[str] = None) -> str:
        if forced_phase is not None:
            return forced_phase
        # Cobb-Douglas marginal return: dM/dT = 0.5*sqrt(P/T), dM/dP = 0.5*sqrt(T/P)
        return "theory" if self.theory_level <= self.practice_level else "practice"

    def _select_next_form(self, for_phase: str) -> CreativeFormSpec:
        """Self-design next challenge balancing escalating complexity (ZPD) with form variety."""
        target_complexity = min(0.96, 0.25 + 0.16 * len([r for r in self._history if r.phase == "practice"]))
        usage_map = self._theory_studied if for_phase == "theory" else self._form_usage

        def _score(spec: CreativeFormSpec) -> float:
            variety_factor = 1.0 / (1.0 + usage_map[spec.form_id])
            zpd_fit = 1.0 - abs(spec.complexity - target_complexity)
            # Slight bonus for stepping strictly above last practiced complexity
            escalation_bonus = 0.18 if (for_phase == "practice" and spec.complexity > self._last_practice_complexity) else 0.0
            return variety_factor * (0.65 + 0.35 * zpd_fit + escalation_bonus)

        return max(self._forms, key=_score)

    def _run_theory_cycle(self, cycle_idx: int, spec: CreativeFormSpec) -> MasteryCycleRecord:
        self._theory_studied[spec.form_id] += 1
        self.organism.binder.bind_inputs(
            [
                {"sender": "poetry_anthology", "message": f"Read exemplars & theory: {spec.theory_topic} ({spec.display_name})"},
                {"filename": f"{spec.form_id}_theory.md", "content": f"# {spec.display_name}\nConstraints: {', '.join(spec.constraints)}\n"},
            ]
        )
        # Diminishing returns if theory runs far ahead of practice
        balance_factor = min(1.25, max(0.35, self.practice_level / max(0.5, self.theory_level)))
        gain = round((0.45 + 0.35 * spec.complexity) * balance_factor, 4)
        self.theory_level = round(self.theory_level + gain, 4)

        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_theory_c{cycle_idx}_{spec.form_id}",
                label=f"theory:{spec.form_id}",
                attributes=("theory", spec.form_id, *spec.constraints[:2]),
                associations=("poetry", "theory", spec.form_id),
                salience=0.82,
                focal_point=(0.60, 0.40, 0.85),
            )
        )
        rec = MasteryCycleRecord(
            cycle=cycle_idx,
            phase="theory",
            form_id=spec.form_id,
            complexity=spec.complexity,
            revision_passes=0,
            initial_draft_fidelity=0.0,
            final_fidelity=0.0,
            theory_level_after=self.theory_level,
            practice_level_after=self.practice_level,
            mastery_after=self.mastery,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
        )
        self._history.append(rec)
        return rec

    def _run_practice_cycle(self, cycle_idx: int, spec: CreativeFormSpec) -> MasteryCycleRecord:
        self._form_usage[spec.form_id] = self._form_usage.get(spec.form_id, 0) + 1
        self._last_practice_complexity = max(self._last_practice_complexity, spec.complexity)

        # Iterative Draft -> InteriorMonologue Critique -> Rewrite loop
        threshold = 0.86
        # Initial draft fidelity is lower on harder forms, higher when theory has been studied
        fidelity = max(0.32, min(0.74, 0.68 - 0.30 * spec.complexity + 0.08 * math.log1p(self.theory_level)))
        initial_fidelity = round(fidelity, 4)
        edit_rate = min(0.68, 0.34 + 0.14 * math.log1p(self.theory_level))

        traces: List[DraftRevisionTrace] = []
        passes = 0
        while passes < 4:
            passes += 1
            passed = fidelity >= threshold
            note = (
                f"Draft pass {passes} on {spec.display_name}: fidelity={fidelity:.3f} "
                f"({'PASS' if passed else 'CRITIQUE -> REWRITE tightening constraints'})"
            )
            self.organism.monologue.speak_internally(
                role="critique" if not passed else "verdict",
                text=note,
                chemicals={"ACh": 0.88, "NE": 0.50, "DA": 0.80 if passed else 0.55, "5-HT": 0.72},
            )
            traces.append(DraftRevisionTrace(passes, round(fidelity, 4), note, passed))
            if passed:
                break
            # Rewrite closes remaining gap to constraint perfection
            fidelity = min(0.99, fidelity + edit_rate * (1.0 - fidelity))

        final_fidelity = round(fidelity, 4)

        # Verify through PreActionGate (vetoing unedited rush submission) and emit via OutputRouter
        def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
            if action_id == "publish_unedited_draft":
                return SimulatedStep(depth, "unedited draft violates form constraints", -2.0, 0.88, [(0.5, 0.5, -0.9)])
            return SimulatedStep(depth, f"publish revised {spec.form_id}", 0.70 + final_fidelity, 0.06, [(0.7, 0.35, 0.95)])

        cert, _ = self.organism.gate.deliberate(
            {"cycle": cycle_idx, "form": spec.form_id},
            ["publish_unedited_draft", f"publish_revised_{spec.form_id}"],
            _unfold,
            horizon=2,
        )
        self.organism.gate.execute_outer_action(
            cert.selected_action,
            lambda act: self.organism.router.emit(
                "file_artifact",
                f"{spec.display_name} ({passes} passes, fidelity {initial_fidelity:.2f}->{final_fidelity:.2f})",
                certificate=cert,
            ),
            certificate=cert,
            return_to_idle_steps=1,
        )

        # Variety + complexity + theory-guided craft growth
        variety_bonus = 1.0 / (1.0 + 0.5 * (self._form_usage[spec.form_id] - 1))
        balance_factor = min(1.25, max(0.35, self.theory_level / max(0.5, self.practice_level)))
        gain = round((0.40 + 0.45 * spec.complexity) * final_fidelity * variety_bonus * balance_factor, 4)
        self.practice_level = round(self.practice_level + gain, 4)

        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_practice_c{cycle_idx}_{spec.form_id}",
                label=f"practice:{spec.form_id}",
                attributes=("practice", "rewrite", spec.form_id, *spec.constraints[:2]),
                associations=("poetry", "practice", spec.form_id),
                salience=0.90,
                focal_point=(0.70, 0.35, 0.92),
            )
        )

        rec = MasteryCycleRecord(
            cycle=cycle_idx,
            phase="practice",
            form_id=spec.form_id,
            complexity=spec.complexity,
            revision_passes=passes,
            initial_draft_fidelity=initial_fidelity,
            final_fidelity=final_fidelity,
            theory_level_after=self.theory_level,
            practice_level_after=self.practice_level,
            mastery_after=self.mastery,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
        )
        self._history.append(rec)
        return rec

    def step(self, forced_phase: Optional[str] = None) -> MasteryCycleRecord:
        cycle_idx = len(self._history) + 1
        phase = self._choose_phase(forced_phase=forced_phase)
        spec = self._select_next_form(for_phase=phase)
        if phase == "theory":
            return self._run_theory_cycle(cycle_idx, spec)
        return self._run_practice_cycle(cycle_idx, spec)

    @classmethod
    def run_mastery_comparison(cls, cycles: int = 10) -> TheoryPracticeAuditReport:
        """Compare Alternating Theory <-> Practice against Theory-Only and Practice-Only over `cycles`."""
        alt = cls()
        for _ in range(cycles):
            alt.step()

        th_only = cls()
        for _ in range(cycles):
            th_only.step(forced_phase="theory")

        pr_only = cls()
        for _ in range(cycles):
            pr_only.step(forced_phase="practice")

        phases = [r.phase for r in alt._history]
        alternations = sum(1 for i in range(1, len(phases)) if phases[i] != phases[i - 1])
        practice_rows = [r for r in alt._history if r.phase == "practice"]
        unique_forms = tuple(dict.fromkeys(r.form_id for r in practice_rows))
        complexities = [r.complexity for r in practice_rows]
        escalated = len(complexities) >= 2 and complexities[-1] > complexities[0]
        rewrites = sum(max(0, r.revision_passes - 1) for r in practice_rows)
        mean_gain = round(
            sum(r.final_fidelity - r.initial_draft_fidelity for r in practice_rows) / max(1, len(practice_rows)),
            4,
        )

        return TheoryPracticeAuditReport(
            total_cycles=len(alt._history),
            theory_cycles=sum(1 for r in alt._history if r.phase == "theory"),
            practice_cycles=len(practice_rows),
            alternations=alternations,
            unique_forms_practiced=unique_forms,
            complexity_escalated=escalated,
            total_rewrites_performed=rewrites,
            mean_draft_to_rewrite_gain=mean_gain,
            alternating_final_mastery=alt.mastery,
            theory_only_final_mastery=th_only.mastery,
            practice_only_final_mastery=pr_only.mastery,
            dominates_unbalanced=(alt.mastery > th_only.mastery and alt.mastery > pr_only.mastery),
            external_monologue_leaks=alt.organism.monologue.external_emission_count,
            cycle_rows=tuple(asdict(r) for r in alt._history),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        """Return JSON-serializable Theory <-> Practice Mastery telemetry for GET /mastery, CLI, and v2.3.0 Model Card."""
        return asdict(cls.run_mastery_comparison(cycles=10))
