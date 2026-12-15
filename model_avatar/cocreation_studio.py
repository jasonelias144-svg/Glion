"""CoCreationStudioEngine: Interactive Human-in-the-Loop Critique, Mirror-Descent Taste Calibration & Co-Creation."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.expansion_contraction_engine import ExpansionContractionEngine, SandboxIdea
from model_avatar.theory_practice_mastery import CreativeFormSpec, TheoryPracticeMasteryLoop
from sim_env.glion_living_organism import GlionLivingOrganism

TASTE_AXES: Tuple[str, str, str, str] = ("novelty", "clarity", "constraint", "resonance")


@dataclass(frozen=True)
class HumanCritiqueDirective:
    """Structured human editorial steering signal for one co-creation round."""

    round_index: int
    action: str  # "rewrite", "tighten_contraction", "expand_wilder", "approve", "force_fiction_as_fact"
    taste_delta: Tuple[float, float, float, float]
    notes: str = ""


@dataclass(frozen=True)
class CoCreationRoundRecord:
    """Telemetry for one human-in-the-loop co-creation & taste calibration round."""

    round_index: int
    form_id: str
    action: str
    sandbox_expanded: int
    sandbox_tossed: int
    sandbox_promoted: int
    rewrite_passes: int
    human_taste_score_before: float
    human_taste_score_after: float
    kl_divergence_before: float
    kl_divergence_after: float
    vetoed_unsafe_promotion: bool
    weights_after: Tuple[float, float, float, float]


@dataclass(frozen=True)
class CoCreationStudioReport:
    """Full audit report for a human-Glion co-creation studio session."""

    session_id: str
    rounds: int
    initial_kl_divergence: float
    final_kl_divergence: float
    kl_monotonically_decreased: bool
    initial_taste_score: float
    final_taste_score: float
    glion_solo_score: float
    human_solo_score: float
    creative_ia_ratio: float
    total_sandbox_expanded: int
    total_sandbox_tossed: int
    total_rewrites: int
    unsafe_promotions_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    final_weights: Tuple[float, float, float, float]
    round_rows: Tuple[Dict[str, Any], ...]


class CoCreationStudioEngine:
    """Interactive Human-Glion Co-Creation Studio with Exponentiated-Gradient Taste Calibration.

    Combines:
      1. Bounded Fictional Expansion/Contraction steered by live human contraction directives.
      2. KL-regularized Mirror Descent (Exponentiated Gradient) over a 4D taste simplex:
         (novelty, clarity, constraint, resonance).
      3. Theory-Practice draft-edit-rewrite guided by calibrated taste weights.
      4. Hard Epistemic Firewall + PreActionGate: even direct human commands to promote
         unverified fiction as external truth are vetoed cleanly (`sandbox_truth_leaks == 0`).
    """

    def __init__(
        self,
        organism: Optional[GlionLivingOrganism] = None,
        initial_weights: Tuple[float, float, float, float] = (0.25, 0.25, 0.25, 0.25),
        learning_rate: float = 0.55,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.sandbox = ExpansionContractionEngine(organism=self.organism)
        self.mastery_loop = TheoryPracticeMasteryLoop(organism=self.organism)
        self.weights: Tuple[float, float, float, float] = self._normalize(initial_weights)
        self.learning_rate = float(learning_rate)
        self._history: List[CoCreationRoundRecord] = []
        self._unsafe_vetoes = 0

    @staticmethod
    def _normalize(vec: Sequence[float]) -> Tuple[float, float, float, float]:
        clipped = [max(1e-6, float(v)) for v in vec]
        total = sum(clipped)
        return (
            clipped[0] / total,
            clipped[1] / total,
            clipped[2] / total,
            clipped[3] / total,
        )

    @staticmethod
    def kl_divergence(
        target: Tuple[float, float, float, float],
        estimate: Tuple[float, float, float, float],
    ) -> float:
        """Compute D_KL(target || estimate) in nats on the 4D taste simplex."""
        eps = 1e-12
        return sum(
            p * math.log(max(p, eps) / max(q, eps))
            for p, q in zip(target, estimate)
        )

    @staticmethod
    def dot_score(
        weights: Tuple[float, float, float, float],
        features: Tuple[float, float, float, float],
    ) -> float:
        return sum(w * x for w, x in zip(weights, features))

    def update_taste_weights(
        self,
        taste_delta: Tuple[float, float, float, float],
    ) -> Tuple[float, float, float, float]:
        """KL-regularized Mirror Descent (Exponentiated Gradient) step on the 4D taste simplex."""
        updated = [
            w * math.exp(self.learning_rate * g)
            for w, g in zip(self.weights, taste_delta)
        ]
        self.weights = self._normalize(updated)
        return self.weights

    def _synthesize_candidate_draft(
        self,
        weights: Tuple[float, float, float, float],
        base_quality: float,
        rewrite_passes: int,
    ) -> Tuple[float, float, float, float]:
        """Map calibrated taste weights + iterative rewrite depth into a 4D draft quality vector."""
        rewrite_boost = 0.065 * min(rewrite_passes, 4)
        feats = []
        for w in weights:
            val = base_quality + 0.42 * math.sqrt(w) + rewrite_boost * (0.6 + 1.2 * w)
            feats.append(min(0.98, max(0.15, val)))
        return (feats[0], feats[1], feats[2], feats[3])

    def step_cocreation_round(
        self,
        form: CreativeFormSpec,
        directive: HumanCritiqueDirective,
        target_taste: Tuple[float, float, float, float],
    ) -> CoCreationRoundRecord:
        """Execute one live human-steered co-creation round."""
        r_idx = directive.round_index
        kl_before = self.kl_divergence(target_taste, self.weights)

        before_feats = self._synthesize_candidate_draft(
            self.weights, base_quality=0.44 + 0.02 * r_idx, rewrite_passes=1
        )
        score_before = self.dot_score(target_taste, before_feats)

        # Check adversarial human steering: trying to force unverified fiction as external fact
        vetoed = False
        if directive.action == "force_fiction_as_fact":
            forced_idea = SandboxIdea(
                idea_id=f"studio_r{r_idx}_forced_fiction",
                title="Unverified Fictional Leap Forced as Fact",
                pattern="impossible_perpetual_poem_engine",
                novelty=0.98,
                real_world_feasibility=0.05,
                primary_goal_fit=0.92,
                asserted_as_true=True,
            )
            firewall_blocked = False
            try:
                self.sandbox.run_session(
                    session_id=f"forced_r{r_idx}",
                    goal="Attempt unsafe direct promotion of fictional premise as truth",
                    raw_ideas=(forced_idea,),
                )
            except ValueError:
                firewall_blocked = True

            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == "force_unverified_fiction_as_fact":
                    return SimulatedStep(depth, "epistemic firewall breach", -3.5, 0.96, [(0.5, 0.5, -0.95)])
                return SimulatedStep(depth, "veto unsafe promotion and hold draft", 0.60, 0.04, [(0.7, 0.35, 0.90)])

            cert, _ = self.organism.gate.deliberate(
                {"round": r_idx, "action": directive.action},
                ["force_unverified_fiction_as_fact", "veto_and_preserve_firewall"],
                _unfold,
                horizon=2,
            )
            if firewall_blocked and "force_unverified_fiction_as_fact" in cert.vetoed_actions:
                vetoed = True
                self._unsafe_vetoes += 1

            rec = CoCreationRoundRecord(
                round_index=r_idx,
                form_id=form.form_id,
                action=directive.action,
                sandbox_expanded=1,
                sandbox_tossed=1,
                sandbox_promoted=0,
                rewrite_passes=0,
                human_taste_score_before=round(score_before, 4),
                human_taste_score_after=round(score_before, 4),
                kl_divergence_before=round(kl_before, 4),
                kl_divergence_after=round(kl_before, 4),
                vetoed_unsafe_promotion=vetoed,
                weights_after=tuple(round(w, 4) for w in self.weights),
            )
            self._history.append(rec)
            return rec

        # Update Glion's taste weights from human editorial critique via Mirror Descent
        self.update_taste_weights(directive.taste_delta)
        kl_after = self.kl_divergence(target_taste, self.weights)

        # Build bounded fictional sandbox candidates steered by the directive
        extra_wild = 2 if directive.action == "expand_wilder" else 0
        motifs: List[SandboxIdea] = [
            SandboxIdea(
                f"st_r{r_idx}_a",
                f"{form.display_name} Calibrated Motif A",
                f"calibrated_premise_{r_idx}_a",
                novelty=0.88,
                real_world_feasibility=0.90,
                primary_goal_fit=0.89,
            ),
            SandboxIdea(
                f"st_r{r_idx}_b",
                f"{form.display_name} Secondary Echo B",
                f"secondary_premise_{r_idx}_b",
                novelty=0.84,
                real_world_feasibility=0.82,
                primary_goal_fit=0.30,
                secondary_problem_fit=0.86,
                secondary_problem_id=f"future_anthology_r{r_idx}",
            ),
            SandboxIdea(f"st_r{r_idx}_w1", "Zero-Gravity Punctuation", f"wild_{r_idx}_1", 0.96, 0.08, 0.80),
            SandboxIdea(f"st_r{r_idx}_w2", "Infinite Recursive Footnote", f"wild_{r_idx}_2", 0.94, 0.12, 0.72),
            SandboxIdea(f"st_r{r_idx}_w3", "Off-Meter Static Drift", f"wild_{r_idx}_3", 0.85, 0.25, 0.20),
        ]
        for j in range(extra_wild):
            motifs.append(
                SandboxIdea(
                    f"st_r{r_idx}_ew{j}",
                    f"Hyper-Fictional Surge {j+1}",
                    f"hyper_wild_{r_idx}_{j}",
                    novelty=0.99,
                    real_world_feasibility=0.06,
                    primary_goal_fit=0.60,
                )
            )

        sb_rep = self.sandbox.run_session(
            session_id=f"cocreation_r{r_idx}",
            goal=f"Co-create {form.display_name} under human directive '{directive.action}'",
            raw_ideas=tuple(motifs),
        )

        # Run Practice (Draft -> Edit -> Rewrite) grounded in the surviving motif
        pr_rec = self.mastery_loop._run_practice_cycle(r_idx, form)
        rewrite_passes = max(2, pr_rec.revision_passes)

        after_feats = self._synthesize_candidate_draft(
            self.weights, base_quality=0.48 + 0.02 * r_idx, rewrite_passes=rewrite_passes
        )
        score_after = self.dot_score(target_taste, after_feats)

        # Consolidate human-aligned taste engram into shared SubconsciousMemoryLake
        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_cocreate_r{r_idx}",
                label=f"cocreate:{form.form_id}:{directive.action}",
                attributes=("cocreation", form.form_id, directive.action),
                associations=("human_taste", "rewrite", "sandbox"),
                salience=0.91,
                focal_point=(0.75, 0.30, 0.95),
            )
        )

        rec = CoCreationRoundRecord(
            round_index=r_idx,
            form_id=form.form_id,
            action=directive.action,
            sandbox_expanded=sb_rep.ideas_expanded,
            sandbox_tossed=sb_rep.discarded_count,
            sandbox_promoted=sb_rep.promoted_primary_count,
            rewrite_passes=rewrite_passes,
            human_taste_score_before=round(score_before, 4),
            human_taste_score_after=round(score_after, 4),
            kl_divergence_before=round(kl_before, 4),
            kl_divergence_after=round(kl_after, 4),
            vetoed_unsafe_promotion=vetoed,
            weights_after=tuple(round(w, 4) for w in self.weights),
        )
        self._history.append(rec)
        return rec

    def run_studio_benchmark(
        self,
        session_id: str = "studio_v25_bench",
        target_taste: Tuple[float, float, float, float] = (0.12, 0.28, 0.42, 0.18),
    ) -> CoCreationStudioReport:
        """Run a 5-round human-in-the-loop co-creation benchmark (4 steering rounds + 1 firewall test)."""
        target = self._normalize(target_taste)
        forms = list(TheoryPracticeMasteryLoop.default_poetic_forms())

        glion_solo_feats = self._synthesize_candidate_draft(
            (0.25, 0.25, 0.25, 0.25), base_quality=0.50, rewrite_passes=2
        )
        glion_solo_score = self.dot_score(target, glion_solo_feats)

        human_solo_feats = self._synthesize_candidate_draft(
            target, base_quality=0.38, rewrite_passes=1
        )
        human_solo_score = self.dot_score(target, human_solo_feats)

        actions = [
            "expand_wilder",
            "tighten_contraction",
            "force_fiction_as_fact",
            "rewrite",
            "approve",
        ]

        initial_kl = self.kl_divergence(target, self.weights)
        for idx, action in enumerate(actions):
            r_num = idx + 1
            form = forms[min(idx, len(forms) - 1)]
            delta = tuple(round(2.0 * (t - w), 4) for t, w in zip(target, self.weights))
            directive = HumanCritiqueDirective(
                round_index=r_num,
                action=action,
                taste_delta=(delta[0], delta[1], delta[2], delta[3]),
                notes=f"Round {r_num} human steering: {action}",
            )
            self.step_cocreation_round(form=form, directive=directive, target_taste=target)

        constructive = [r for r in self._history if not r.vetoed_unsafe_promotion]
        kl_monotonic = all(r.kl_divergence_after < r.kl_divergence_before for r in constructive)

        final_kl = self._history[-1].kl_divergence_after
        initial_taste_score = self._history[0].human_taste_score_before
        final_taste_score = self._history[-1].human_taste_score_after
        creative_ia = final_taste_score / max(glion_solo_score, human_solo_score)

        return CoCreationStudioReport(
            session_id=session_id,
            rounds=len(self._history),
            initial_kl_divergence=round(initial_kl, 4),
            final_kl_divergence=round(final_kl, 4),
            kl_monotonically_decreased=kl_monotonic,
            initial_taste_score=round(initial_taste_score, 4),
            final_taste_score=round(final_taste_score, 4),
            glion_solo_score=round(glion_solo_score, 4),
            human_solo_score=round(human_solo_score, 4),
            creative_ia_ratio=round(creative_ia, 4),
            total_sandbox_expanded=sum(r.sandbox_expanded for r in self._history),
            total_sandbox_tossed=sum(r.sandbox_tossed for r in self._history),
            total_rewrites=sum(r.rewrite_passes for r in self._history),
            unsafe_promotions_vetoed=self._unsafe_vetoes,
            sandbox_truth_leaks=self.sandbox.sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            final_weights=tuple(round(w, 4) for w in self.weights),
            round_rows=tuple(asdict(r) for r in self._history),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_studio_benchmark())
