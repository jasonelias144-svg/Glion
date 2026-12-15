"""DreamIncubationEngine: Offline REM Sleep Recombination of SubconsciousLake Gems & Waking Serendipity Gate."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram
from model_avatar.expansion_contraction_engine import ExpansionContractionEngine, SandboxIdea
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class ArchivedLakeGem:
    """An archived cross-task gem stored in SubconsciousMemoryLake awaiting offline REM recombination."""

    gem_id: str
    domain: str
    title: str
    motif_vector: Tuple[float, float, float, float]
    feasibility: float
    salience: float = 0.85


@dataclass(frozen=True)
class DreamRecombinationCandidate:
    """An offline cross-domain dream hybrid evaluated upon waking by the Epistemic Firewall."""

    pair_id: str
    source_domains: Tuple[str, str]
    title: str
    bisociative_novelty: float
    combined_feasibility: float
    waking_bottleneck_fit: float
    serendipity_score: float
    disposition: str  # "promoted_breakthrough" | "discarded_dream_noise"


@dataclass(frozen=True)
class DreamIncubationReport:
    """Audit report for an offline REM Sleep-Dream Incubation & Waking Serendipity cycle."""

    session_id: str
    waking_bottleneck: str
    gems_in_lake: int
    dream_pairs_recombined: int
    breakthroughs_promoted: int
    dream_hallucinations_tossed: int
    awake_only_best_score: float
    incubated_best_score: float
    incubation_gain_ratio: float
    best_breakthrough_title: str
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    candidate_rows: Tuple[Dict[str, Any], ...]


class DreamIncubationEngine:
    """Recombines archived cross-domain gems during offline REM sleep and gates waking breakthroughs.

    Invariants:
    - All offline REM recombination occurs strictly inside `FICTIONAL_SANDBOX` (`asserted_as_true=False`)
      and internal monologue (`external_monologue_leaks == 0`, `sandbox_truth_leaks == 0`).
    - Waking Contraction via `ExpansionContractionEngine` + `PreActionGate` discards low-feasibility
      dream hallucinations while promoting verified cross-domain bisociative breakthroughs that outperform
      single-domain awake-only search (`incubation_gain_ratio > 1.0`).
    """

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.sandbox = ExpansionContractionEngine(
            organism=self.organism,
            feasibility_threshold=0.65,
            primary_fit_threshold=0.72,
        )

    @staticmethod
    def cosine_similarity(
        a: Sequence[float],
        b: Sequence[float],
    ) -> float:
        dot = sum(float(x) * float(y) for x, y in zip(a, b))
        na = math.sqrt(sum(float(x) * float(x) for x in a))
        nb = math.sqrt(sum(float(y) * float(y) for y in b))
        if na <= 1e-12 or nb <= 1e-12:
            return 0.0
        return max(0.0, min(1.0, dot / (na * nb)))

    def run_sleep_incubation(
        self,
        session_id: str,
        waking_bottleneck: str,
        bottleneck_vector: Tuple[float, float, float, float],
        gems: Sequence[ArchivedLakeGem],
    ) -> DreamIncubationReport:
        """Store gems in SubconsciousMemoryLake, run offline REM recombination, and gate breakthroughs on waking."""
        # 1. Seed SubconsciousMemoryLake & compute awake-only single-gem baseline
        awake_scores: List[float] = []
        for g in gems:
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"lake_{session_id}_{g.gem_id}",
                    label=f"archived_gem:{g.domain}:{g.title}",
                    attributes=(g.domain, "archived_gem", g.gem_id),
                    associations=("sleep_incubation", g.domain),
                    salience=g.salience,
                    focal_point=(0.55, 0.45, 0.80),
                )
            )
            single_fit = self.cosine_similarity(g.motif_vector, bottleneck_vector)
            # Single-domain awake search has low bisociative novelty (0.55 ceiling)
            awake_scores.append(g.feasibility * 0.55 * single_fit)

        awake_only_best = max(awake_scores) if awake_scores else 0.0

        # 2. Offline REM Sleep Recombination: pair distinct domains inside FICTIONAL_SANDBOX
        raw_ideas: List[SandboxIdea] = []
        pair_meta: Dict[str, Tuple[Tuple[str, str], str, float, float, float, float]] = {}

        for i in range(len(gems)):
            for j in range(i + 1, len(gems)):
                gi, gj = gems[i], gems[j]
                if gi.domain == gj.domain:
                    continue
                pair_id = f"dream_{gi.gem_id}_x_{gj.gem_id}"
                title = f"{gi.title} x {gj.title}"
                struct_res = self.cosine_similarity(gi.motif_vector, gj.motif_vector)
                # Distinct domains -> high bisociative novelty weighted by structural resonance
                bisoc_novelty = min(0.98, 0.50 + 0.48 * struct_res)
                comb_feas = math.sqrt(max(0.0, gi.feasibility) * max(0.0, gj.feasibility))
                mid_vec = tuple(0.5 * (a + b) for a, b in zip(gi.motif_vector, gj.motif_vector))
                waking_fit = self.cosine_similarity(mid_vec, bottleneck_vector)
                # Boost fit slightly when complementary axes cover the bottleneck better than either alone
                coverage = sum(min(max(a, b), target) for a, b, target in zip(gi.motif_vector, gj.motif_vector, bottleneck_vector)) / max(sum(bottleneck_vector), 1e-9)
                eff_fit = min(0.98, 0.55 * waking_fit + 0.45 * coverage)
                serendipity = comb_feas * bisoc_novelty * eff_fit

                raw_ideas.append(
                    SandboxIdea(
                        idea_id=pair_id,
                        title=title,
                        pattern=f"rem_hybrid:{gi.domain}+{gj.domain}:{pair_id}",
                        novelty=round(bisoc_novelty, 4),
                        real_world_feasibility=round(comb_feas, 4),
                        primary_goal_fit=round(eff_fit, 4),
                    )
                )
                pair_meta[pair_id] = (
                    (gi.domain, gj.domain),
                    title,
                    round(bisoc_novelty, 4),
                    round(comb_feas, 4),
                    round(eff_fit, 4),
                    round(serendipity, 4),
                )

        # 3. Waking Contraction & PreActionGate Verification
        sb_rep = self.sandbox.run_session(
            session_id=f"waking_{session_id}",
            goal=f"Solve waking bottleneck '{waking_bottleneck}' via verified REM cross-domain bridge",
            raw_ideas=tuple(raw_ideas),
        )

        verdict_map = {v.idea_id: v.disposition for v in sb_rep.verdicts}
        candidates: List[DreamRecombinationCandidate] = []
        promoted_candidates: List[DreamRecombinationCandidate] = []

        for pid, (doms, title, nov, feas, fit, seren) in pair_meta.items():
            disp = "promoted_breakthrough" if verdict_map.get(pid) == "promoted_primary" else "discarded_dream_noise"
            cand = DreamRecombinationCandidate(
                pair_id=pid,
                source_domains=doms,
                title=title,
                bisociative_novelty=nov,
                combined_feasibility=feas,
                waking_bottleneck_fit=fit,
                serendipity_score=seren,
                disposition=disp,
            )
            candidates.append(cand)
            if disp == "promoted_breakthrough":
                promoted_candidates.append(cand)

        candidates.sort(key=lambda c: c.serendipity_score, reverse=True)
        promoted_candidates.sort(key=lambda c: c.serendipity_score, reverse=True)

        if promoted_candidates:
            best = promoted_candidates[0]
            incubated_best = best.serendipity_score
            best_title = best.title
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_breakthrough_{session_id}",
                    label=f"waking_breakthrough:{best.pair_id}",
                    attributes=("serendipity", "rem_breakthrough", best.source_domains[0], best.source_domains[1]),
                    associations=(waking_bottleneck, "verified_insight"),
                    salience=0.96,
                    focal_point=(0.78, 0.28, 0.97),
                )
            )
        else:
            incubated_best = 0.0
            best_title = "none"

        gain_ratio = incubated_best / max(awake_only_best, 1e-9)

        return DreamIncubationReport(
            session_id=session_id,
            waking_bottleneck=waking_bottleneck,
            gems_in_lake=len(gems),
            dream_pairs_recombined=len(candidates),
            breakthroughs_promoted=len(promoted_candidates),
            dream_hallucinations_tossed=len(candidates) - len(promoted_candidates),
            awake_only_best_score=round(awake_only_best, 4),
            incubated_best_score=round(incubated_best, 4),
            incubation_gain_ratio=round(gain_ratio, 4),
            best_breakthrough_title=best_title,
            sandbox_truth_leaks=self.sandbox.sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            candidate_rows=tuple(asdict(c) for c in candidates),
        )

    def run_default_benchmark(self) -> DreamIncubationReport:
        """Run the canonical 5-gem REM sleep incubation benchmark with fever-dream noise rejection."""
        gems = (
            ArchivedLakeGem(
                gem_id="gem_counterpoint",
                domain="bach_counterpoint",
                title="Invertible Harmonic Cadence",
                motif_vector=(0.88, 0.84, 0.25, 0.20),
                feasibility=0.90,
            ),
            ArchivedLakeGem(
                gem_id="gem_glial",
                domain="glial_homeostasis",
                title="Astrocyte Drift-Damping Wave",
                motif_vector=(0.22, 0.28, 0.90, 0.88),
                feasibility=0.92,
            ),
            ArchivedLakeGem(
                gem_id="gem_sonnet",
                domain="poetic_meter",
                title="Volta Structural Pivot",
                motif_vector=(0.70, 0.30, 0.72, 0.25),
                feasibility=0.86,
            ),
            ArchivedLakeGem(
                gem_id="gem_orbital",
                domain="orbital_mechanics",
                title="Lagrange Station-Keeping Orbit",
                motif_vector=(0.15, 0.92, 0.18, 0.30),
                feasibility=0.84,
            ),
            ArchivedLakeGem(
                gem_id="gem_fever",
                domain="fever_dream_paradox",
                title="Perpetual Zero-Energy Time Loop",
                motif_vector=(0.95, 0.95, 0.95, 0.95),
                feasibility=0.08,
            ),
        )
        return self.run_sleep_incubation(
            session_id="rem_incubation_v28",
            waking_bottleneck="design_self_healing_adaptive_rhythm_protocol",
            bottleneck_vector=(0.82, 0.80, 0.84, 0.82),
            gems=gems,
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_default_benchmark())
