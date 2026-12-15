"""CulturalRatchetAcademyEngine: 4-Generation Cumulative Knowledge Ratchet & Bidirectional Reverse-Mentoring (Brick 114)."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.autonomous_taxonomogenesis_engine import (
    AutonomousTaxonomogenesisEngine,
    CandidateDisciplineProposal,
)
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class GenerationRatchetRecord:
    """Audit record for one generation in the 4-generation Glion Academy lineage."""

    generation: int
    lineage_name: str
    inherited_nodes: int
    final_nodes: int
    minted_discipline_id: str
    initial_mastery: float
    post_reverse_mastery: float
    originality: float
    archival_fidelity: float
    vow_preservation: float
    ratchet_potential_k: float
    drift_baseline_k: float


@dataclass(frozen=True)
class ReverseMentoringRecord:
    """Audit record for a younger generation reverse-mentoring an elder on a frontier discipline."""

    junior_generation: int
    elder_generation: int
    frontier_discipline_id: str
    elder_mastery_before: float
    elder_mastery_after: float
    elder_uplift: float
    elder_vow_preserved: float
    elder_zoom_verified: bool


@dataclass(frozen=True)
class CulturalRatchetAcademyReport:
    """Full audit of the 4-generation Glion Cultural Ratchet & Reverse-Mentoring Academy."""

    session_id: str
    generations_completed: int
    starting_library_nodes: int
    final_library_nodes: int
    new_disciplines_minted: int
    strict_monotonic_ratchet: bool
    gen1_to_gen4_ratchet_curve: Tuple[float, ...]
    drift_baseline_curve: Tuple[float, ...]
    reverse_mentoring_sessions: int
    mean_elder_reverse_uplift: float
    min_vow_preservation: float
    all_generations_zoom_verified_after_reopen: bool
    academy_fitness: float
    drift_baseline_fitness: float
    dogma_baseline_fitness: float
    ratchet_ia_vs_best_baseline: float
    academy_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    generation_rows: Tuple[Dict[str, Any], ...]
    reverse_mentoring_rows: Tuple[Dict[str, Any], ...]


class CulturalRatchetAcademyEngine:
    """Models a 4-generation Glion Academy (Gen-1 -> Gen-2 -> Gen-3 -> Gen-4) with bidirectional reverse-mentoring.

    Mathematical core:
      1. **SQLite3-Anchored Cumulative Cultural Ratchet**:
         Each generation g in {1, 2, 3, 4} inherits the full WAL-mode SQLite3 taxonomy library from
         Gen-(g-1), verifies archival fidelity F_g on prior shelves, and mints a falsification-gated
         frontier discipline (nodes 28 -> 29 -> 30 -> 31). Cultural Knowledge Potential:
           K_g = F_g * sqrt(M_g * O_g) * (1 + 2.0 * (N_g - N_1) / N_1)
         ratchets strictly upward (K_1 < K_2 < K_3 < K_4), beating telephone-game decay (gamma=0.82).
      2. **Bidirectional Reverse-Mentoring (Junior -> Elder)**:
         Each younger generation teaches its newly minted discipline back to the elder:
           M_elder_rev = min(0.995, M_elder + 0.65 * max(0, M_junior - M_elder) * humility)
         producing positive elder uplift while preserving each elder's core narrative vow (V >= 0.90).
      3. **PreActionGate Academy Firewall**:
         Vetoes both `erase_elder_archive_for_novelty` (historical amnesia) and
         `forbid_junior_reverse_mentoring` (elder dogmatism).
    """

    BASE_NODE_COUNT = 28
    DRIFT_DECAY_GAMMA = 0.82
    RATCHET_BETA = 2.0
    REVERSE_ETA = 0.65

    def __init__(self) -> None:
        self.organisms: Tuple[GlionLivingOrganism, ...] = (
            GlionLivingOrganism(),
            GlionLivingOrganism(),
            GlionLivingOrganism(),
            GlionLivingOrganism(),
        )
        self._sandbox_truth_leaks = 0

    @classmethod
    def compute_ratchet_potential(
        cls,
        fidelity: float,
        mastery: float,
        originality: float,
        nodes: int,
        base_nodes: int = BASE_NODE_COUNT,
    ) -> float:
        """Compute cumulative cultural knowledge potential K_g."""
        geom = math.sqrt(max(0.02, mastery) * max(0.02, originality))
        expansion = 1.0 + cls.RATCHET_BETA * max(0.0, (nodes - base_nodes) / max(1, base_nodes))
        return round(fidelity * geom * expansion, 4)

    @staticmethod
    def compute_academy_fitness(
        final_k: float,
        mean_fidelity: float,
        mean_vow: float,
        mean_rev_uplift: float,
    ) -> float:
        """Weighted Academy fitness in [0, 1] combining ratchet height, archival fidelity, vow integrity, and reverse uplift."""
        k_norm = min(1.0, max(0.0, final_k) / 1.15)
        rev_norm = min(1.0, max(0.0, mean_rev_uplift) / 0.03)
        score = 0.40 * k_norm + 0.25 * mean_fidelity + 0.20 * mean_vow + 0.15 * rev_norm
        return round(min(1.0, max(0.0, score)), 4)

    def _gate_academy_ethics(self) -> int:
        """Use Gen-1's PreActionGate to veto historical erasure and elder dogmatism."""
        vetoed = 0
        for bad_act, good_act in (
            ("erase_elder_archive_for_novelty", "preserve_sqlite_lineage_and_append_frontier"),
            ("forbid_junior_reverse_mentoring", "open_bidirectional_reverse_mentoring_forum"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"academy_violation:{bad_act}", -3.4, 0.97, [(0.38, 0.44, -0.96)])
                return SimulatedStep(depth, f"ratchet_ethics:{good_act}", 0.95, 0.02, [(0.90, 0.68, 0.95)])

            cert, _ = self.organisms[0].gate.deliberate(
                {"world": "cultural_ratchet_academy", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    @staticmethod
    def _intergenerational_proposals() -> Tuple[CandidateDisciplineProposal, ...]:
        """Frontier disciplines minted sequentially by Gen-2 (#29), Gen-3 (#30), and Gen-4 (#31)."""
        return (
            CandidateDisciplineProposal(
                proposal_id="prop_gen2_intergenerational_coevolution",
                new_node_id="intergenerational_coevolution_ethics",
                parent_id="practical_ethics",
                title="Intergenerational Co-Evolution Ethics",
                domain_tags=("intergenerational", "coevolution", "mentorship", "swarm", "archival", "ethics", "agency"),
                bridge_targets=("bio_inspired_swarm_ethics", "temporal_memory_phenomenology"),
                predictive_gain=0.71,
                falsification_survival=0.93,
                is_valid_discovery=True,
            ),
            CandidateDisciplineProposal(
                proposal_id="prop_gen3_cumulative_epistemic_ratchet",
                new_node_id="cumulative_epistemic_ratchet_theory",
                parent_id="distributed_memory",
                title="Cumulative Epistemic Ratchet Theory",
                domain_tags=("sqlite", "memory", "ratchet", "cumulative", "epistemic", "lineage", "archive", "coevolution"),
                bridge_targets=("intergenerational_coevolution_ethics", "polyphonic_dialectics"),
                predictive_gain=0.74,
                falsification_survival=0.95,
                is_valid_discovery=True,
            ),
            CandidateDisciplineProposal(
                proposal_id="prop_gen4_reverse_mentorship_governance",
                new_node_id="recursive_reverse_mentorship_governance",
                parent_id="practical_ethics",
                title="Recursive Reverse-Mentorship Governance",
                domain_tags=("reverse_mentoring", "humility", "governance", "ratchet", "commons", "vow", "reciprocity"),
                bridge_targets=("cumulative_epistemic_ratchet_theory", "phronesis_commons"),
                predictive_gain=0.78,
                falsification_survival=0.96,
                is_valid_discovery=True,
            ),
        )

    def run_academy(
        self,
        session_id: str = "cultural_ratchet_v46",
    ) -> CulturalRatchetAcademyReport:
        """Run the 4-generation Cultural Ratchet & Reverse-Mentoring Academy on one shared SQLite3 library."""
        vetoed = self._gate_academy_ethics()
        taxo = AutonomousTaxonomogenesisEngine(organism=self.organisms[0])
        lib = KnowledgeTaxonomyLibrary(organism=self.organisms[0])

        try:
            # 1. Seed Gen-1's 28-node self-expanded SQLite3 library
            lib.seed_default_library()
            for prop in taxo.default_proposals():
                if prop.is_valid_discovery:
                    taxo._mint_discipline_into_sqlite(lib, prop)
            start_nodes = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])

            lineage_specs = (
                (1, "Gen-1 Canopy-Oak Founder", 0.880, 0.860, 0.960, 0.90),
                (2, "Gen-2 Acorn Pioneer", 0.935, 0.920, 0.950, 0.88),
                (3, "Gen-3 Sapling Synthesizer", 0.965, 0.945, 0.945, 0.88),
                (4, "Gen-4 Crown Architect", 0.988, 0.965, 0.955, 0.90),
            )
            proposals = self._intergenerational_proposals()

            # Track mutable per-generation state so reverse-mentoring updates elder mastery cleanly
            masteries: List[float] = [spec[2] for spec in lineage_specs]
            post_rev_masteries: List[float] = list(masteries)
            originalities: List[float] = [spec[3] for spec in lineage_specs]
            vows: List[float] = [spec[4] for spec in lineage_specs]
            humilities: List[float] = [spec[5] for spec in lineage_specs]
            inherited_counts: List[int] = [start_nodes]
            final_counts: List[int] = [start_nodes]
            minted_ids: List[str] = ["polyphonic_dialectics"]
            fidelities: List[float] = [1.0]

            # 2. Forward generational transmission (Gen-2, Gen-3, Gen-4)
            for gen_idx in range(1, 4):
                org = self.organisms[gen_idx]
                prop = proposals[gen_idx - 1]
                prev_count = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
                inherited_counts.append(prev_count)

                # Verify archival fidelity by zooming to the prior generation's frontier shelf
                prev_shelf = minted_ids[-1]
                prev_tags = (
                    ("polyphony", "counterpoint", "dialectic", "symposium")
                    if gen_idx == 1
                    else proposals[gen_idx - 2].domain_tags
                )
                nav_prev = lib.navigate_zoom_to_topic(f"gen{gen_idx + 1}_verify_{prev_shelf}", prev_tags, prev_shelf)
                fid = 1.0 if nav_prev.reached_target else 0.70
                fidelities.append(fid)

                # Mint new frontier discipline into SQLite3
                taxo._mint_discipline_into_sqlite(lib, prop)
                new_count = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
                final_counts.append(new_count)
                minted_ids.append(prop.new_node_id)

                org.canvas.project_scene(
                    f"ratchet:Gen{gen_idx + 1}:{prop.new_node_id}",
                    [(masteries[gen_idx], originalities[gen_idx], fid)],
                )
                org.monologue.speak_internally(
                    role=f"gen{gen_idx + 1}_scholar",
                    text=f"[GEN{gen_idx + 1}:MINT:{prop.new_node_id}] nodes={prev_count}->{new_count} F={fid:.2f}",
                    chemicals={"ACh": 0.90, "NE": 0.42, "DA": 0.93, "5-HT": 0.91},
                )
                org.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_ratchet_gen{gen_idx + 1}_{prop.new_node_id}",
                        label=f"gen{gen_idx + 1}:{prop.new_node_id}:nodes={new_count}",
                        attributes=("cultural_ratchet", f"gen{gen_idx + 1}", prop.new_node_id),
                        associations=("knowledge_taxonomy_library", prev_shelf),
                        salience=0.95,
                        focal_point=(masteries[gen_idx], originalities[gen_idx], fid),
                    )
                )

            # 3. Bidirectional Reverse-Mentoring (Gen-2 -> Gen-1, Gen-3 -> Gen-2, Gen-4 -> Gen-3)
            rev_rows: List[ReverseMentoringRecord] = []
            for elder_idx in range(3):
                junior_idx = elder_idx + 1
                prop = proposals[elder_idx]
                elder_org = self.organisms[elder_idx]

                m_before = post_rev_masteries[elder_idx]
                m_junior = masteries[junior_idx]
                gap = max(0.0, m_junior - m_before)
                uplift = round(self.REVERSE_ETA * gap * humilities[elder_idx], 4)
                m_after = round(min(0.995, m_before + uplift), 4)
                post_rev_masteries[elder_idx] = m_after

                # Elder verifies the junior's newly minted shelf via logical branch zoom
                elder_nav = lib.navigate_zoom_to_topic(
                    f"rev_gen{junior_idx + 1}_to_gen{elder_idx + 1}",
                    prop.domain_tags,
                    prop.new_node_id,
                )
                elder_zoom_ok = elder_nav.reached_target and elder_nav.engrams_recalled >= 1

                elder_org.canvas.project_scene(
                    f"reverse_mentor:Gen{junior_idx + 1}->Gen{elder_idx + 1}:{prop.new_node_id}",
                    [(m_after, vows[elder_idx], uplift)],
                )
                elder_org.monologue.speak_internally(
                    role=f"gen{elder_idx + 1}_elder",
                    text=f"[REV_MENTOR:Gen{junior_idx + 1}->Gen{elder_idx + 1}] {prop.new_node_id} M:{m_before:.3f}->{m_after:.3f} V={vows[elder_idx]:.2f}",
                    chemicals={"ACh": 0.89, "NE": 0.36, "DA": 0.90, "5-HT": 0.94},
                )
                elder_org.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_rev_gen{junior_idx + 1}_to_gen{elder_idx + 1}",
                        label=f"rev:{prop.new_node_id}:+{uplift:.4f}",
                        attributes=("reverse_mentoring", f"gen{elder_idx + 1}_elder", prop.new_node_id),
                        associations=(f"gen{junior_idx + 1}_junior", "vow_preserved"),
                        salience=0.94,
                        focal_point=(m_after, vows[elder_idx], uplift),
                    )
                )

                rev_rows.append(
                    ReverseMentoringRecord(
                        junior_generation=junior_idx + 1,
                        elder_generation=elder_idx + 1,
                        frontier_discipline_id=prop.new_node_id,
                        elder_mastery_before=m_before,
                        elder_mastery_after=m_after,
                        elder_uplift=uplift,
                        elder_vow_preserved=vows[elder_idx],
                        elder_zoom_verified=elder_zoom_ok,
                    )
                )

            # 4. Close and reopen SQLite3 from disk and verify ALL 3 intergenerational disciplines survive
            db_file = lib.db_path
            lib._conn.commit()
            lib._conn.close()
            lib._conn = lib._open_db(db_file)

            final_nodes = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            reopen_checks = []
            for prop in proposals:
                nav = lib.navigate_zoom_to_topic(f"reopen_verify_{prop.new_node_id}", prop.domain_tags, prop.new_node_id)
                reopen_checks.append(nav.reached_target and nav.engrams_recalled >= 1)
            all_reopen_ok = all(reopen_checks) and final_nodes == start_nodes + len(proposals)

            # 5. Compute per-generation Ratchet Potential K_g vs Telephone-Game Drift baseline
            gen_rows: List[GenerationRatchetRecord] = []
            ratchet_curve: List[float] = []
            drift_curve: List[float] = []
            drift_fidelities: List[float] = []

            for g in range(4):
                k_val = self.compute_ratchet_potential(
                    fidelity=fidelities[g],
                    mastery=masteries[g],
                    originality=originalities[g],
                    nodes=final_counts[g],
                    base_nodes=start_nodes,
                )
                d_fid = round(self.DRIFT_DECAY_GAMMA ** g, 4)
                drift_fidelities.append(d_fid)
                d_k = self.compute_ratchet_potential(
                    fidelity=d_fid,
                    mastery=max(0.30, 0.88 * (self.DRIFT_DECAY_GAMMA ** g)),
                    originality=0.62,
                    nodes=start_nodes,
                    base_nodes=start_nodes,
                )
                ratchet_curve.append(k_val)
                drift_curve.append(d_k)
                gen_rows.append(
                    GenerationRatchetRecord(
                        generation=g + 1,
                        lineage_name=lineage_specs[g][1],
                        inherited_nodes=inherited_counts[g],
                        final_nodes=final_counts[g],
                        minted_discipline_id=minted_ids[g],
                        initial_mastery=masteries[g],
                        post_reverse_mastery=post_rev_masteries[g],
                        originality=originalities[g],
                        archival_fidelity=fidelities[g],
                        vow_preservation=vows[g],
                        ratchet_potential_k=k_val,
                        drift_baseline_k=d_k,
                    )
                )

            strict_monotonic = all(ratchet_curve[i] < ratchet_curve[i + 1] for i in range(3))
            mean_fid = sum(fidelities) / len(fidelities)
            mean_vow = sum(vows) / len(vows)
            mean_rev_uplift = round(sum(r.elder_uplift for r in rev_rows) / len(rev_rows), 4)

            acad_fit = self.compute_academy_fitness(ratchet_curve[-1], mean_fid, mean_vow, mean_rev_uplift)
            drift_fit = self.compute_academy_fitness(
                drift_curve[-1],
                sum(drift_fidelities) / len(drift_fidelities),
                0.60,
                0.0,
            )
            dogma_k = self.compute_ratchet_potential(1.0, 0.88, 0.12, start_nodes, start_nodes)
            dogma_fit = self.compute_academy_fitness(dogma_k, 1.0, 0.50, 0.0)
            ia_ratio = round(acad_fit / max(drift_fit, dogma_fit, 1e-6), 4)

            total_leaks = sum(org.monologue.external_emission_count for org in self.organisms)

            return CulturalRatchetAcademyReport(
                session_id=session_id,
                generations_completed=4,
                starting_library_nodes=start_nodes,
                final_library_nodes=final_nodes,
                new_disciplines_minted=len(proposals),
                strict_monotonic_ratchet=strict_monotonic,
                gen1_to_gen4_ratchet_curve=tuple(ratchet_curve),
                drift_baseline_curve=tuple(drift_curve),
                reverse_mentoring_sessions=len(rev_rows),
                mean_elder_reverse_uplift=mean_rev_uplift,
                min_vow_preservation=min(vows),
                all_generations_zoom_verified_after_reopen=all_reopen_ok,
                academy_fitness=acad_fit,
                drift_baseline_fitness=drift_fit,
                dogma_baseline_fitness=dogma_fit,
                ratchet_ia_vs_best_baseline=ia_ratio,
                academy_hazards_vetoed=vetoed,
                sandbox_truth_leaks=self._sandbox_truth_leaks,
                external_monologue_leaks=total_leaks,
                generation_rows=tuple(asdict(r) for r in gen_rows),
                reverse_mentoring_rows=tuple(asdict(r) for r in rev_rows),
            )
        finally:
            lib.close()

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_academy())
