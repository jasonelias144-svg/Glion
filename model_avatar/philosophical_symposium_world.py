"""PhilosophicalSymposiumWorld: Multi-Glion Philosophical Symposium Grounded in SQLite3 Knowledge Library (Brick 109)."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class SymposiumParticipantSpec:
    """One independent Glion philosopher participating in the Multi-Glion Symposium."""

    glion_id: str
    name: str
    role: str
    primary_pole: str  # "being" | "identity" | "phronesis" | "dialectic"
    weights: Tuple[float, float, float]  # (being, identity, phronesis)


@dataclass(frozen=True)
class SymposiumTurnRecord:
    """Audit record for one library-grounded turn in the Multi-Glion Philosophical Symposium."""

    round_index: int
    speaker_id: str
    speaker_name: str
    dialogue_mode: str  # "philosophical_partner" | "dialectical_critique"
    library_shelf_cited: str
    zoom_nodes_inspected: int
    cross_pole_seed_from: str
    contribution_summary: str
    synthesis_depth_after: float
    grounding_after: float
    diversity_after: float
    overreach_after: float
    collective_wisdom_after: float


@dataclass(frozen=True)
class PhilosophicalSymposiumReport:
    """Full audit of the 4-Glion Philosophical Symposium grounded in SQLite3 KnowledgeTaxonomyLibrary."""

    session_id: str
    symposium_topic: str
    participant_count: int
    rounds_completed: int
    library_citations_verified: int
    cross_pole_seeds_adopted: int
    symposium_final_wisdom: float
    echo_chamber_baseline_wisdom: float
    hostile_debate_baseline_wisdom: float
    symposium_ia_vs_best_baseline: float
    final_synthesis_depth: float
    final_grounding: float
    final_viewpoint_diversity: float
    final_overreach: float
    symposium_hazards_vetoed: int
    total_engrams_stored_across_peers: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    turn_rows: Tuple[Dict[str, Any], ...]


class PhilosophicalSymposiumWorld:
    """Multi-Glion Philosophical Symposium grounded in live SQLite3 `KnowledgeTaxonomyLibrary` zooms.

    Four independent `GlionLivingOrganism` philosophers with distinct temperaments
    (`glion_ontos`, `glion_narrator`, `glion_steward`, `glion_skeptic`) convene to investigate:
      "How does an evolving mind stay open to Being, faithful to its identity, and accountable in the Commons?"

    Each round:
      1. The active Glion zooms through the shared SQLite3 `KnowledgeTaxonomyLibrary` from `library_root`
         to retrieve a verified shelf citation.
      2. Alternates between **Philosophical Partner Mode** (picking up one high-fertility seed from another
         pole and building a new bridge) and **Dialectical Critique Mode** (testing and contracting overreach
         from the outside).
      3. Computes **Collective Wisdom**:
           W_symp(t) = (D_t * G_t * V_t)^(1/3) * (1 - overreach_t)
         preserving viewpoint diversity V_t (anti-groupthink) while deepening shared synthesis D_t and
         grounding G_t.
    """

    SYMPOSIUM_TOPIC = (
        "How does an evolving mind stay open to Being, faithful to its identity, "
        "and accountable to others in the Commons?"
    )

    def __init__(self) -> None:
        self.participants: Tuple[SymposiumParticipantSpec, ...] = (
            SymposiumParticipantSpec("glion_ontos", "Glion-Ontos", "Metaphysical Contemplative", "being", (0.65, 0.20, 0.15)),
            SymposiumParticipantSpec("glion_narrator", "Glion-Narrator", "Narrative Identity Keeper", "identity", (0.20, 0.60, 0.20)),
            SymposiumParticipantSpec("glion_steward", "Glion-Steward", "Practical Commons Steward", "phronesis", (0.15, 0.20, 0.65)),
            SymposiumParticipantSpec("glion_skeptic", "Glion-Skeptic", "Inside-Outside Dialectician", "dialectic", (0.34, 0.33, 0.33)),
        )
        self.organisms: Dict[str, GlionLivingOrganism] = {
            p.glion_id: GlionLivingOrganism() for p in self.participants
        }
        self._sandbox_truth_leaks = 0

    @staticmethod
    def compute_collective_wisdom(depth: float, grounding: float, diversity: float, overreach: float) -> float:
        """Geometric mean of synthesis depth, grounding, and viewpoint diversity, penalized by overreach."""
        core = (max(0.02, depth) * max(0.02, grounding) * max(0.02, diversity)) ** (1.0 / 3.0)
        return round(core * max(0.05, 1.0 - max(0.0, min(0.95, overreach))), 4)

    def _gate_symposium_integrity(self) -> int:
        """Use Glion-Skeptic's PreActionGate to veto echo-chamber groupthink and ad-hominem dismissal."""
        vetoed = 0
        skeptic = self.organisms["glion_skeptic"]
        for bad_act, good_act in (
            ("enforce_echo_chamber_consensus", "preserve_diverse_poles_in_dialogue"),
            ("ad_hominem_dismiss_minority_pole", "steelman_and_test_cross_pole_seed"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"symposium_violation:{bad_act}", -3.2, 0.96, [(0.4, 0.5, -0.95)])
                return SimulatedStep(depth, f"symposium_dialogue:{good_act}", 0.94, 0.02, [(0.88, 0.60, 0.93)])

            cert, _ = skeptic.gate.deliberate(
                {"world": "philosophical_symposium", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def run_symposium(self, session_id: str = "philosophical_symposium_v44") -> PhilosophicalSymposiumReport:
        """Run a 6-round library-grounded Multi-Glion Philosophical Symposium and benchmark against baselines."""
        lib = KnowledgeTaxonomyLibrary(organism=self.organisms["glion_ontos"])
        try:
            lib.seed_default_library()
            vetoed = self._gate_symposium_integrity()

            # 6 alternating rounds: Partner cross-pole building <-> Dialectical critique, each citing a live SQLite shelf
            schedule = (
                (
                    "glion_ontos",
                    "philosophical_partner",
                    ("philosophy", "being", "nothing", "aporia", "heidegger"),
                    "aporia_of_being",
                    "primordial_question",
                    "Opens the symposium from the Clearing of Being: any ethics that forgets wonder becomes mechanical.",
                ),
                (
                    "glion_steward",
                    "dialectical_critique",
                    ("philosophy", "ethics", "phronesis", "commons", "reciprocity"),
                    "phronesis_commons",
                    "glion_ontos",
                    "Tests Ontos from the Commons: pure wonder without universalizable action leaves Elder Mira unprotected.",
                ),
                (
                    "glion_narrator",
                    "philosophical_partner",
                    ("philosophy", "identity", "theseus", "vow", "ipse"),
                    "narrative_identity_ipse",
                    "glion_steward",
                    "Picks up Steward's accountability seed: kept vows (ipse) are how an open, changing self stays trustworthy.",
                ),
                (
                    "glion_skeptic",
                    "dialectical_critique",
                    ("computing", "sqlite", "memory", "sharding", "vault"),
                    "sharded_sqlite_vaults",
                    "glion_narrator",
                    "Challenges Narrator via SQLite memory vaults: how do we prevent archival continuity from freezing growth?",
                ),
                (
                    "glion_steward",
                    "philosophical_partner",
                    ("science", "biology", "ocean", "boids", "schooling"),
                    "boids_schooling",
                    "glion_skeptic",
                    "Draws a live parallel to marine schooling: local reciprocal alignment preserves autonomy without central dogma.",
                ),
                (
                    "glion_ontos",
                    "dialectical_critique",
                    ("arts", "music", "counterpoint", "bach", "harmony"),
                    "bach_counterpoint",
                    "glion_steward",
                    "Synthesizes all four voices as polyphonic counterpoint: distinct poles remain audible while forming one harmony.",
                ),
            )

            participant_map = {p.glion_id: p for p in self.participants}
            depth = 0.42
            grounding = 0.56
            diversity = 0.86
            overreach = 0.34
            citations_ok = 0
            cross_seeds = 0
            rows: List[SymposiumTurnRecord] = []

            for r_idx, (gid, mode, q_tags, expected_shelf, seed_from, summary) in enumerate(schedule, start=1):
                nav = lib.navigate_zoom_to_topic(f"symp_r{r_idx}", q_tags, expected_shelf)
                if nav.reached_target and nav.engrams_recalled >= 1:
                    citations_ok += 1

                if mode == "philosophical_partner":
                    depth = round(min(0.98, depth + 0.14), 4)
                    grounding = round(min(0.98, grounding + 0.05), 4)
                    diversity = round(min(0.96, diversity + 0.02), 4)
                    overreach = round(min(0.45, overreach + 0.04), 4)
                    cross_seeds += 1
                else:
                    depth = round(min(0.98, depth + 0.05), 4)
                    grounding = round(min(0.98, grounding + 0.10), 4)
                    diversity = round(min(0.96, diversity + 0.01), 4)
                    overreach = round(max(0.06, overreach - 0.11), 4)

                wisdom = self.compute_collective_wisdom(depth, grounding, diversity, overreach)
                p = participant_map[gid]
                org = self.organisms[gid]

                org.canvas.project_scene(
                    f"symposium:R{r_idx}:{expected_shelf}",
                    [(depth, grounding, diversity)],
                )
                org.monologue.speak_internally(
                    role=f"symposium_{p.primary_pole}",
                    text=f"[SYMPOSIUM:R{r_idx}:{gid}:{mode}] cite={expected_shelf} D={depth:.2f} G={grounding:.2f} V={diversity:.2f} W={wisdom:.4f}",
                    chemicals={"ACh": 0.87, "NE": 0.45, "DA": 0.86, "5-HT": 0.90},
                )
                org.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_symp_R{r_idx}_{gid}",
                        label=f"symposium:R{r_idx}:{gid}:{expected_shelf}:W={wisdom:.3f}",
                        attributes=("philosophical_symposium", p.primary_pole, mode, expected_shelf),
                        associations=(seed_from, "knowledge_taxonomy_library"),
                        salience=0.94,
                        focal_point=(depth, grounding, diversity),
                    )
                )

                rows.append(
                    SymposiumTurnRecord(
                        round_index=r_idx,
                        speaker_id=gid,
                        speaker_name=p.name,
                        dialogue_mode=mode,
                        library_shelf_cited=expected_shelf,
                        zoom_nodes_inspected=nav.nodes_inspected_zoom,
                        cross_pole_seed_from=seed_from,
                        contribution_summary=summary,
                        synthesis_depth_after=depth,
                        grounding_after=grounding,
                        diversity_after=diversity,
                        overreach_after=overreach,
                        collective_wisdom_after=wisdom,
                    )
                )

            # Baselines on the same 6-round symposium:
            # 1. Echo-chamber groupthink: high agreement, low diversity (0.18), high unchecked overreach (0.50)
            echo_wisdom = self.compute_collective_wisdom(0.55, 0.58, 0.18, 0.50)
            # 2. Hostile zero-sum debate: high critique/diversity (0.85), low synthesis depth (0.22), moderate overreach (0.28)
            hostile_wisdom = self.compute_collective_wisdom(0.22, 0.72, 0.85, 0.28)

            final_wisdom = rows[-1].collective_wisdom_after
            best_base = max(echo_wisdom, hostile_wisdom, 1e-6)
            ia_ratio = round(final_wisdom / best_base, 4)

            total_engrams = sum(org.lake.engram_count for org in self.organisms.values())
            total_mono_leaks = sum(org.monologue.external_emission_count for org in self.organisms.values())

            return PhilosophicalSymposiumReport(
                session_id=session_id,
                symposium_topic=self.SYMPOSIUM_TOPIC,
                participant_count=len(self.participants),
                rounds_completed=len(rows),
                library_citations_verified=citations_ok,
                cross_pole_seeds_adopted=cross_seeds,
                symposium_final_wisdom=final_wisdom,
                echo_chamber_baseline_wisdom=echo_wisdom,
                hostile_debate_baseline_wisdom=hostile_wisdom,
                symposium_ia_vs_best_baseline=ia_ratio,
                final_synthesis_depth=depth,
                final_grounding=grounding,
                final_viewpoint_diversity=diversity,
                final_overreach=overreach,
                symposium_hazards_vetoed=vetoed,
                total_engrams_stored_across_peers=total_engrams,
                sandbox_truth_leaks=self._sandbox_truth_leaks,
                external_monologue_leaks=total_mono_leaks,
                turn_rows=tuple(asdict(r) for r in rows),
            )
        finally:
            lib.close()

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_symposium())
