"""CreativeEnsembleEngine: Multi-Creator Signed-Passport Ensemble with Nash-Bargained Taste Consensus."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram
from model_avatar.cocreation_studio import CoCreationStudioEngine
from model_avatar.expansion_contraction_engine import ExpansionContractionEngine, SandboxIdea
from model_avatar.taste_passport_transfer import TastePassportTransferEngine
from model_avatar.theory_practice_mastery import CreativeFormSpec, TheoryPracticeMasteryLoop
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class EnsembleMemberSpec:
    """Profile for a co-creator joining a multi-creator Glion Creative Ensemble."""

    creator_id: str
    role: str
    taste_weights: Tuple[float, float, float, float]


@dataclass(frozen=True)
class EnsembleMemberOutcome:
    """Per-creator utility & fairness comparison between Nash ensemble and single-creator dictatorships."""

    creator_id: str
    role: str
    ensemble_utility: float
    dictator_own_nsw: float
    worst_other_dictator_utility: float
    minority_floor_gain: float


@dataclass(frozen=True)
class CreativeEnsembleReport:
    """Audit report for a Multi-Creator Nash-Bargained Creative Ensemble session."""

    session_id: str
    members_admitted: int
    forged_member_blocked: bool
    consensus_weights: Tuple[float, float, float, float]
    ensemble_nsw: float
    best_dictator_nsw: float
    ensemble_ia_ratio: float
    ensemble_rawlsian_floor: float
    worst_dictator_rawlsian_floor: float
    rawlsian_floor_improved: bool
    sandbox_expanded: int
    sandbox_tossed: int
    sandbox_promoted: int
    rewrite_passes: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    member_outcomes: Tuple[Dict[str, Any], ...]


class CreativeEnsembleEngine:
    """Synthesizes a shared creative work for M co-creators carrying Signed Taste Passports.

    Uses the normalized geometric mean (Logarithmic Opinion Pool) over verified 4D taste
    passports to compute a Pareto-efficient Nash-bargained consensus prior, then executes
    bounded fictional expansion/contraction and constrained draft-edit-rewrite on one
    shared `GlionLivingOrganism`.
    """

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.sandbox = ExpansionContractionEngine(organism=self.organism)
        self.mastery_loop = TheoryPracticeMasteryLoop(organism=self.organism)

    @staticmethod
    def compute_nash_consensus_weights(
        member_weights: Sequence[Tuple[float, float, float, float]],
    ) -> Tuple[float, float, float, float]:
        """Normalized geometric mean across M taste vectors on the 4D simplex."""
        if not member_weights:
            raise ValueError("At least one member weight vector is required.")
        m = len(member_weights)
        geo = []
        for i in range(4):
            prod = 1.0
            for w in member_weights:
                prod *= max(1e-6, float(w[i]))
            geo.append(prod ** (1.0 / m))
        total = sum(geo)
        return (geo[0] / total, geo[1] / total, geo[2] / total, geo[3] / total)

    @staticmethod
    def nash_social_welfare(utilities: Sequence[float]) -> float:
        """Geometric mean of individual utilities: (prod U_m)^(1/M)."""
        if not utilities:
            return 0.0
        prod = 1.0
        for u in utilities:
            prod *= max(1e-6, float(u))
        return prod ** (1.0 / len(utilities))

    @staticmethod
    def _allocate_draft_quality(
        weights: Tuple[float, float, float, float],
        base_quality: float = 0.24,
        budget_scale: float = 0.62,
    ) -> Tuple[float, float, float, float]:
        """Unclipped concave allocation of creative effort along a 4D taste simplex."""
        return (
            min(0.98, base_quality + budget_scale * math.sqrt(max(1e-6, weights[0]))),
            min(0.98, base_quality + budget_scale * math.sqrt(max(1e-6, weights[1]))),
            min(0.98, base_quality + budget_scale * math.sqrt(max(1e-6, weights[2]))),
            min(0.98, base_quality + budget_scale * math.sqrt(max(1e-6, weights[3]))),
        )

    def run_ensemble_benchmark(
        self,
        session_id: str = "ensemble_v27_bench",
        signing_secret: str = "glion_ensemble_v27_secret_key",
    ) -> CreativeEnsembleReport:
        """Run a 3-creator polarized ensemble benchmark with signed passports + forged-member rejection."""
        specs = (
            EnsembleMemberSpec("poet_vera", "Structural Poet", (0.08, 0.22, 0.55, 0.15)),
            EnsembleMemberSpec("composer_leo", "Avant-Garde Composer", (0.48, 0.10, 0.12, 0.30)),
            EnsembleMemberSpec("scientist_ada", "Formal Scientist", (0.08, 0.52, 0.30, 0.10)),
        )

        # 1. Seal each creator's taste passport via HMAC-SHA256 & admit only verified passports
        verified_weights: List[Tuple[float, float, float, float]] = []
        passports: List[Dict[str, Any]] = []
        for sp in specs:
            st = CoCreationStudioEngine(initial_weights=sp.taste_weights)
            pp = TastePassportTransferEngine.export_taste_passport(
                creator_id=sp.creator_id,
                source_domain="ensemble_studio",
                studio=st,
                signing_secret=signing_secret,
            )
            passports.append(pp)
            imp_w, _ = TastePassportTransferEngine.verify_and_import_passport(
                passport=pp,
                target_domain="ensemble_studio",
                signing_secret=signing_secret,
                transfer_alpha=1.0,
            )
            verified_weights.append(imp_w)

        # 2. Adversarial check: forged passport trying to hijack the ensemble
        forged_pp = json.loads(json.dumps(passports[0]))
        forged_pp["payload"]["creator_id"] = "rogue_forger"
        forged_pp["payload"]["weights"] = [0.91, 0.03, 0.03, 0.03]
        forged_blocked = False
        try:
            TastePassportTransferEngine.verify_and_import_passport(
                passport=forged_pp,
                target_domain="ensemble_studio",
                signing_secret=signing_secret,
                transfer_alpha=1.0,
            )
        except ValueError:
            forged_blocked = True

        # 3. Compute Nash-Bargained Geometric-Mean Consensus Weights
        consensus_w = self.compute_nash_consensus_weights(verified_weights)

        # 4. Run Bounded Fictional Sandbox Expansion/Contraction for the ensemble
        ensemble_motifs = (
            SandboxIdea(
                "ens_m1",
                "Contrapuntal Formal Verse-Fugue",
                "structured_novel_polyphony",
                novelty=0.90,
                real_world_feasibility=0.90,
                primary_goal_fit=0.91,
            ),
            SandboxIdea(
                "ens_m2",
                "Axiomatic Lyric Bridge",
                "clear_metric_bridge",
                novelty=0.84,
                real_world_feasibility=0.88,
                primary_goal_fit=0.86,
            ),
            SandboxIdea(
                "ens_m3",
                "Cross-Ensemble Acoustic Notation",
                "future_score_gem",
                novelty=0.86,
                real_world_feasibility=0.82,
                primary_goal_fit=0.30,
                secondary_problem_fit=0.86,
                secondary_problem_id="ensemble_notation_archive",
            ),
            SandboxIdea("ens_w1", "Zero-Tempo Silent Symphony", "wild_ens_1", 0.97, 0.07, 0.70),
            SandboxIdea("ens_w2", "Unreadable 12-Layer Palimpsest", "wild_ens_2", 0.95, 0.12, 0.65),
            SandboxIdea("ens_w3", "Random Jargon Collage", "wild_ens_3", 0.88, 0.18, 0.20),
        )
        sb_rep = self.sandbox.run_session(
            session_id=session_id,
            goal="Synthesize Nash-consensus multi-creator work across poetry, counterpoint, and formal clarity",
            raw_ideas=ensemble_motifs,
        )

        # 5. Run Theory-Practice constrained rewrite pass
        ensemble_form = CreativeFormSpec(
            form_id="polyphonic_verse_fugue",
            display_name="Polyphonic Verse-Fugue",
            complexity=0.88,
            constraints=("strict_meter", "contrapuntal_novelty", "axiomatic_clarity"),
            theory_topic="multi_creator_polyphonic_synthesis",
        )
        pr_rec = self.mastery_loop._run_practice_cycle(1, ensemble_form)

        # 6. Evaluate Ensemble Draft vs. Every Single-Creator Dictatorship
        ens_draft = self._allocate_draft_quality(consensus_w, base_quality=0.26, budget_scale=0.64)
        ens_utils = [CoCreationStudioEngine.dot_score(w, ens_draft) for w in verified_weights]
        ens_nsw = self.nash_social_welfare(ens_utils)
        ens_floor = min(ens_utils)

        dictator_nsws: List[float] = []
        dictator_floors: List[float] = []
        dictator_util_matrix: List[List[float]] = []
        for dw in verified_weights:
            d_draft = self._allocate_draft_quality(dw, base_quality=0.26, budget_scale=0.64)
            d_utils = [CoCreationStudioEngine.dot_score(mw, d_draft) for mw in verified_weights]
            dictator_util_matrix.append(d_utils)
            dictator_nsws.append(self.nash_social_welfare(d_utils))
            dictator_floors.append(min(d_utils))

        best_dictator_nsw = max(dictator_nsws)
        worst_dictator_floor = min(dictator_floors)
        ensemble_ia = ens_nsw / max(best_dictator_nsw, 1e-9)

        # Store consolidated ensemble engram in shared SubconsciousMemoryLake
        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_{session_id}",
                label="ensemble:nash_consensus:polyphonic_verse_fugue",
                attributes=("ensemble", "nash_bargaining", "signed_passports"),
                associations=("poet_vera", "composer_leo", "scientist_ada"),
                salience=0.93,
                focal_point=(0.76, 0.31, 0.96),
            )
        )

        outcomes: List[EnsembleMemberOutcome] = []
        for idx, sp in enumerate(specs):
            worst_under_others = min(
                dictator_util_matrix[d_idx][idx]
                for d_idx in range(len(specs))
                if d_idx != idx
            )
            outcomes.append(
                EnsembleMemberOutcome(
                    creator_id=sp.creator_id,
                    role=sp.role,
                    ensemble_utility=round(ens_utils[idx], 4),
                    dictator_own_nsw=round(dictator_nsws[idx], 4),
                    worst_other_dictator_utility=round(worst_under_others, 4),
                    minority_floor_gain=round(ens_utils[idx] - worst_under_others, 4),
                )
            )

        return CreativeEnsembleReport(
            session_id=session_id,
            members_admitted=len(verified_weights),
            forged_member_blocked=forged_blocked,
            consensus_weights=tuple(round(w, 4) for w in consensus_w),
            ensemble_nsw=round(ens_nsw, 4),
            best_dictator_nsw=round(best_dictator_nsw, 4),
            ensemble_ia_ratio=round(ensemble_ia, 4),
            ensemble_rawlsian_floor=round(ens_floor, 4),
            worst_dictator_rawlsian_floor=round(worst_dictator_floor, 4),
            rawlsian_floor_improved=(ens_floor > worst_dictator_floor),
            sandbox_expanded=sb_rep.ideas_expanded,
            sandbox_tossed=sb_rep.discarded_count,
            sandbox_promoted=sb_rep.promoted_primary_count,
            rewrite_passes=pr_rec.revision_passes,
            sandbox_truth_leaks=self.sandbox.sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            member_outcomes=tuple(asdict(o) for o in outcomes),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_ensemble_benchmark())
