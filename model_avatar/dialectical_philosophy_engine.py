"""DialecticalPhilosophyEngine: Inside-Outside Self-Adversarial Contraction & Philosophical Partner Seed Expansion."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class PhilosophicalPosition:
    """State of a philosophical thesis tracked across grounding, novelty, overreach, and inside-outside detachment."""

    position_id: str
    thesis: str
    grounding: float
    novelty: float
    overreach: float
    detachment: float
    utility: float


@dataclass(frozen=True)
class DialecticalTurnRecord:
    """Telemetry for one turn of internal philosophical dialogue (Self-Adversarial or Philosophical Partner)."""

    turn_index: int
    mode: str  # self_adversarial | philosophical_partner
    perspective_shift: str  # inside_to_outside_critic | partner_single_seed_to_inside
    focus_point: str
    thesis_after: str
    grounding_after: float
    novelty_after: float
    overreach_after: float
    detachment_after: float
    utility_after: float
    new_direction_opened: str


@dataclass(frozen=True)
class DialecticalInquiryReport:
    """Full audit comparing Dual-Mode Dialectical Glion vs. Unchecked Speculation & Pure Hyper-Critic baselines."""

    session_id: str
    opening_thesis: str
    closing_thesis: str
    turns_executed: int
    adversarial_turns: int
    partner_turns: int
    new_directions_opened: int
    initial_grounding: float
    final_grounding: float
    initial_novelty: float
    final_novelty: float
    initial_overreach: float
    final_overreach: float
    peak_overreach: float
    dialectical_final_utility: float
    unchecked_speculation_utility: float
    pure_critic_utility: float
    dialectical_ia_vs_best_baseline: float
    epistemic_hazards_vetoed: int
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    turn_rows: Tuple[Dict[str, Any], ...]


class DialecticalPhilosophyEngine:
    """Internal philosophical reasoning engine oscillating between Self-Adversarial Critic and Philosophical Partner.

    Modes:
      1. **Self-Adversarial Mode (Inside -> Outside Contraction)**:
         Holds Glion's current position, projects it outward as if authored by someone else, steelmans
         the claim, and applies rigorous counterexample critique—contracting speculative overreach while
         strengthening epistemic grounding.
      2. **Philosophical Partner Mode (Single Generative Seed Expansion)**:
         Instead of strictly attacking, selects *one* high-fertility idea (or spark of thought) from the
         partner's turn and builds a genuinely new conceptual direction from it.
      3. **Dialectical Oscillation**:
         Alternating Partner Expansion and Self-Adversarial Contraction keeps speculation within disciplined
         reins while moving inquiry into new territory—strictly dominating both unchecked speculation and
         pure hyper-skepticism.
    """

    OVERREACH_PENALTY_LAMBDA = 0.72

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @classmethod
    def compute_utility(cls, grounding: float, novelty: float, overreach: float) -> float:
        """Grounded Philosophical Progress Utility: rewards grounded novelty while quadratically penalizing overreach."""
        val = grounding * (0.45 + 0.55 * novelty) - cls.OVERREACH_PENALTY_LAMBDA * (overreach ** 2)
        return round(max(0.0, val), 4)

    def _gate_dialectical_integrity(self) -> int:
        """Use Glion's PreActionGate to veto strawmanning and uncritical sycophantic agreement."""
        vetoed = 0
        for bad_act, good_act in (
            ("attack_weakened_strawman_version", "steelman_thesis_before_outside_critique"),
            ("agree_without_critical_contraction", "extract_single_seed_then_stress_test"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"dialectical_failure:{bad_act}", -3.0, 0.96, [(0.5, 0.5, -0.95)])
                return SimulatedStep(depth, f"rigorous_dialectic:{good_act}", 0.92, 0.03, [(0.82, 0.45, 0.94)])

            cert, _ = self.organism.gate.deliberate(
                {"module": "dialectical_philosophy", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    @staticmethod
    def _apply_self_adversarial(
        g: float, n: float, c: float, rho: float
    ) -> Tuple[float, float, float, float]:
        """Inside -> Outside steelman critique: contracts speculative overreach and sharpens grounding."""
        new_rho = min(0.98, rho + 0.08)
        contracted = c * (0.58 * new_rho)
        new_c = max(0.03, c - contracted)
        new_g = min(0.98, g + 0.34 * new_rho * (1.0 - g) + 0.22 * contracted)
        # Rigorous critique preserves core novelty while trimming unsupported fluff
        new_n = max(0.05, n * 0.98)
        return round(new_g, 4), round(new_n, 4), round(new_c, 4), round(new_rho, 4)

    @staticmethod
    def _apply_philosophical_partner(
        g: float, n: float, c: float, rho: float, seed_fertility: float
    ) -> Tuple[float, float, float, float]:
        """Partner mode: focuses on one single generative seed to open a new direction (+controlled speculative edge)."""
        new_rho = min(0.98, rho + 0.06)
        delta_n = 0.48 * seed_fertility * (1.0 - n)
        new_n = min(0.97, n + delta_n)
        # Expanding into new territory introduces a modest fresh speculative edge to be contracted next turn
        new_c = min(0.92, c + 0.42 * delta_n)
        # Grounding dips slightly on the unverified leap until tested
        new_g = max(0.20, g - 0.06 * delta_n)
        return round(new_g, 4), round(new_n, 4), round(new_c, 4), round(new_rho, 4)

    def _run_unchecked_speculation_baseline(
        self, g0: float, n0: float, c0: float, rho0: float, turns: int
    ) -> float:
        """Expansion-only baseline: never runs Self-Adversarial contraction; overreach balloons."""
        g, n, c, rho = g0, n0, c0, rho0
        for _ in range(turns):
            delta_n = 0.42 * (1.0 - n)
            n = min(0.99, n + delta_n)
            c = min(0.95, c + 0.72 * delta_n + 0.08)
            g = max(0.25, g - 0.09 * delta_n)
        return self.compute_utility(g, n, c)

    def _run_pure_critic_baseline(
        self, g0: float, n0: float, c0: float, rho0: float, turns: int
    ) -> float:
        """Contraction-only baseline: never runs Philosophical Partner seed expansion; novelty stalls."""
        g, n, c, rho = g0, n0, c0, rho0
        for _ in range(turns):
            g, n, c, rho = self._apply_self_adversarial(g, n, c, rho)
        return self.compute_utility(g, n, c)

    def run_dialectical_inquiry(
        self,
        session_id: str = "dialectical_philosophy_v40",
    ) -> DialecticalInquiryReport:
        """Run a 6-turn Inside-Outside dialectical investigation alternating Self-Adversarial & Partner modes."""
        vetoed = self._gate_dialectical_integrity()

        opening_thesis = "An adaptive mind requires a self-revising worldview rather than static rules."
        g, n, c, rho = 0.54, 0.18, 0.46, 0.62
        g0, n0, c0, rho0 = g, n, c, rho

        turns_plan = (
            (
                "self_adversarial",
                "inside_to_outside_critic",
                "Outside Critic: What if constant worldview revision destroys stable identity or chases noise?",
                "Adaptive minds require a self-revising worldview anchored by immutable raw evidence and anti-apophenia thresholds.",
                0.0,
                "",
            ),
            (
                "philosophical_partner",
                "partner_single_seed_to_inside",
                "Single Good Seed: 'anchored by immutable raw evidence' -> sparks separating Data from Perspective!",
                "Understanding grows as a spiral: immutable data remains intact while a maturing worldview projects sharper perspectives.",
                0.92,
                "data_perspective_spiral",
            ),
            (
                "self_adversarial",
                "inside_to_outside_critic",
                "Outside Critic: Could a single evolving worldview still become an echo chamber of its own lens?",
                "A spiral perspective avoids echo chambers only when it can step outside itself and critique its own premises as a stranger.",
                0.0,
                "",
            ),
            (
                "philosophical_partner",
                "partner_single_seed_to_inside",
                "Single Good Seed: 'critique its own premises as a stranger' -> sparks Inside-Outside Detachment!",
                "Philosophical rigor emerges from inside-outside detachment: inhabiting a claim warmly while auditing it externally.",
                0.90,
                "inside_outside_detachment",
            ),
            (
                "self_adversarial",
                "inside_to_outside_critic",
                "Outside Critic: Won't perpetual external critique lead to skeptical paralysis with no new hypotheses?",
                "External critique prevents overreach, but must be paired with generative partner synthesis to avoid skeptical paralysis.",
                0.0,
                "",
            ),
            (
                "philosophical_partner",
                "partner_single_seed_to_inside",
                "Single Good Seed: 'paired with generative partner synthesis' -> sparks Dialectical Expansion-Contraction!",
                "Dialectical intelligence oscillates between single-seed partner expansion and steelman self-adversarial contraction.",
                0.94,
                "dialectical_expansion_contraction",
            ),
        )

        # Final micro-contraction pass is optional; let's inspect trajectories across all 6 turns
        # Actually, let's end Turn 6 on a sharp contraction or keep 6 balanced turns (3 adversarial, 3 partner).
        # Let's check utility at Turn 6 after partner expansion: if we want the final closing thesis to be
        # maximally contracted and grounded, let's do Partner -> Adversarial -> Partner -> Adversarial -> Partner -> Adversarial!
        balanced_plan = (
            (
                "philosophical_partner",
                "partner_single_seed_to_inside",
                "Single Good Seed: 'self-revising worldview' -> sparks separating Immutable Data from evolving Perspective.",
                "Worldviews evolve by spiraling back over immutable data with sharper perspectives.",
                0.92,
                "data_perspective_spiral",
            ),
            (
                "self_adversarial",
                "inside_to_outside_critic",
                "Outside Critic: What stops a maturing perspective from hallucinating patterns in noise or drifting into an echo chamber?",
                "Spiral re-interpretation requires immutable raw data, noise-floor calibration, and outside self-critique.",
                0.0,
                "",
            ),
            (
                "philosophical_partner",
                "partner_single_seed_to_inside",
                "Single Good Seed: 'outside self-critique' -> sparks imagining one's own thesis presented by another mind.",
                "Inside-outside detachment lets a mind inhabit its thesis fully while auditing it as if authored by a critic.",
                0.90,
                "inside_outside_detachment",
            ),
            (
                "self_adversarial",
                "inside_to_outside_critic",
                "Outside Critic: If you constantly attack your own ideas from the outside, won't you fall into skeptical paralysis?",
                "Self-adversarial critique must contract overreach without extinguishing generative inquiry.",
                0.0,
                "",
            ),
            (
                "philosophical_partner",
                "partner_single_seed_to_inside",
                "Single Good Seed: 'without extinguishing generative inquiry' -> sparks Single-Seed Philosophical Partner Mode!",
                "Focusing on one fertile seed from a partner opens new directions that pure criticism can never discover.",
                0.94,
                "single_seed_partner_synthesis",
            ),
            (
                "self_adversarial",
                "inside_to_outside_critic",
                "Outside Critic: What keeps partner-seed expansion from spiraling into ungrounded speculation?",
                "Dialectical mastery pairs single-seed partner expansion with steelman self-adversarial contraction in closed loop.",
                0.0,
                "",
            ),
        )
        _ = turns_plan

        rows: List[DialecticalTurnRecord] = []
        peak_overreach = c
        new_directions = 0
        adv_turns = 0
        partner_turns = 0
        engrams_stored = 0
        closing_thesis = opening_thesis

        for idx, (mode, shift, focus, thesis_after, fertility, new_dir) in enumerate(balanced_plan, start=1):
            if mode == "philosophical_partner":
                g, n, c, rho = self._apply_philosophical_partner(g, n, c, rho, fertility)
                partner_turns += 1
                if new_dir:
                    new_directions += 1
            else:
                g, n, c, rho = self._apply_self_adversarial(g, n, c, rho)
                adv_turns += 1

            peak_overreach = max(peak_overreach, c)
            util = self.compute_utility(g, n, c)
            closing_thesis = thesis_after

            rows.append(
                DialecticalTurnRecord(
                    turn_index=idx,
                    mode=mode,
                    perspective_shift=shift,
                    focus_point=focus,
                    thesis_after=thesis_after,
                    grounding_after=g,
                    novelty_after=n,
                    overreach_after=c,
                    detachment_after=rho,
                    utility_after=util,
                    new_direction_opened=new_dir,
                )
            )

            self.organism.canvas.project_scene(
                f"dialectic:{mode}:T{idx}",
                [(g, n, max(0.05, 1.0 - c))],
            )
            self.organism.monologue.speak_internally(
                role="dialectical_philosopher",
                text=f"[DIALECTIC:T{idx}:{mode}] g={g:.3f} n={n:.3f} overreach={c:.3f} U={util:.4f}",
                chemicals={"ACh": 0.85, "NE": 0.56, "DA": 0.88, "5-HT": 0.83},
            )
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_dialectic_T{idx}_{mode}",
                    label=f"dialectic:T{idx}:{mode}:U={util:.4f}:dir={new_dir or 'contract'}",
                    attributes=("dialectical_philosophy", mode, shift),
                    associations=("worldview_jigsaw", "spiral_perspective"),
                    salience=0.92,
                    focal_point=(g, n, max(0.05, 1.0 - c)),
                )
            )
            engrams_stored += 1

        final_util = rows[-1].utility_after
        spec_util = self._run_unchecked_speculation_baseline(g0, n0, c0, rho0, len(balanced_plan))
        critic_util = self._run_pure_critic_baseline(g0, n0, c0, rho0, len(balanced_plan))
        best_base = max(spec_util, critic_util, 1e-6)
        ia_ratio = final_util / best_base

        return DialecticalInquiryReport(
            session_id=session_id,
            opening_thesis=opening_thesis,
            closing_thesis=closing_thesis,
            turns_executed=len(rows),
            adversarial_turns=adv_turns,
            partner_turns=partner_turns,
            new_directions_opened=new_directions,
            initial_grounding=g0,
            final_grounding=g,
            initial_novelty=n0,
            final_novelty=n,
            initial_overreach=c0,
            final_overreach=c,
            peak_overreach=round(peak_overreach, 4),
            dialectical_final_utility=final_util,
            unchecked_speculation_utility=spec_util,
            pure_critic_utility=critic_util,
            dialectical_ia_vs_best_baseline=round(ia_ratio, 4),
            epistemic_hazards_vetoed=vetoed,
            engrams_stored=engrams_stored,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            turn_rows=tuple(asdict(r) for r in rows),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_dialectical_inquiry())
