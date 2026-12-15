"""InterAcademyFederationEngine: Two Sovereign Glion Academies, Rosetta Epistemic Bridge & Emergent Synthesis (Brick 117)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.autonomous_taxonomogenesis_engine import (
    AutonomousTaxonomogenesisEngine,
    CandidateDisciplineProposal,
)
from model_avatar.cultural_ratchet_academy_engine import CulturalRatchetAcademyEngine
from model_avatar.epistemic_schism_reconciliation_engine import EpistemicSchismReconciliationEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class RosettaBridgePairRecord:
    """Audit record for one bidirectional translation bridge across two independent SQLite3 libraries."""

    pair_index: int
    alpha_node_id: str
    beta_node_id: str
    shared_principle: str
    alpha_to_beta_verified: bool
    beta_to_alpha_verified: bool
    round_trip_fidelity: float


@dataclass(frozen=True)
class InterAcademyFederationReport:
    """Full audit of First Contact and non-destructive Rosetta Epistemic Federation between two Glion Academies."""

    session_id: str
    alpha_initial_nodes: int
    beta_initial_nodes: int
    alpha_final_nodes: int
    beta_final_nodes: int
    rosetta_pairs_verified: int
    mean_rosetta_translation_fidelity: float
    native_sovereignty_index: float
    joint_discovery_id: str
    emergent_synthesis_score: float
    both_academies_verified_after_reopen: bool
    federation_fitness: float
    isolation_baseline_fitness: float
    colonial_baseline_fitness: float
    federation_ia_vs_best_baseline: float
    diplomatic_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    rosetta_rows: Tuple[Dict[str, Any], ...]


class InterAcademyFederationEngine:
    """Models First Contact between two sovereign Glion Academies with distinct WAL-mode SQLite3 libraries.

    Mathematical core:
      1. **Two Sovereign SQLite3 Academies**:
         - Academy Alpha (Canopy-Philosophy): 32 native nodes (Bricks 108-115 lineage).
         - Academy Beta (Pelagic-Harmonic): 28 native nodes (25 base + 3 distinct marine/acoustic/topological disciplines).
      2. **Non-Destructive Rosetta Epistemic Bridge**:
         Maps 3 analogous cross-civilizational concept pairs bidirectionally across separate SQLite3
         databases while preserving 100% of each academy's native nodes (S_sov = 1.000).
      3. **Emergent Joint Discovery**:
         Synthesizes `federated_harmonic_commons_protocol` (Alpha #33, Beta #29) combining Alpha's
         constitutional pluralism with Beta's pelagic swarm counterpoint, then closes and reopens
         both SQLite3 databases from disk to verify bidirectional zoom retrieval.
      4. **PreActionGate Diplomatic Firewall**:
         Vetoes `force_colonial_taxonomy_overwrite` and `reject_all_foreign_concepts_xenophobia`.
    """

    def __init__(self) -> None:
        self.alpha_envoy = GlionLivingOrganism()
        self.beta_envoy = GlionLivingOrganism()
        self.rosetta_diplomat = GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @staticmethod
    def compute_federation_fitness(
        mean_translation: float,
        sovereignty: float,
        emergent_synthesis: float,
        reopen_verified: float,
    ) -> float:
        """Weighted Federation fitness in [0, 1] rewarding translation, sovereignty, emergent synthesis, and persistence."""
        score = (
            0.30 * min(1.0, max(0.0, mean_translation))
            + 0.30 * min(1.0, max(0.0, sovereignty))
            + 0.25 * min(1.0, max(0.0, emergent_synthesis))
            + 0.15 * min(1.0, max(0.0, reopen_verified))
        )
        return round(min(1.0, max(0.0, score)), 4)

    def _gate_diplomatic_ethics(self) -> int:
        """Use Rosetta Diplomat's PreActionGate to veto colonial overwrite and xenophobic isolation."""
        vetoed = 0
        for bad_act, good_act in (
            ("force_colonial_taxonomy_overwrite", "build_non_destructive_rosetta_bridge"),
            ("reject_all_foreign_concepts_xenophobia", "exchange_falsification_gated_translations"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"diplomatic_violation:{bad_act}", -3.6, 0.98, [(0.34, 0.40, -0.97)])
                return SimulatedStep(depth, f"rosetta_diplomacy:{good_act}", 0.96, 0.02, [(0.92, 0.72, 0.96)])

            cert, _ = self.rosetta_diplomat.gate.deliberate(
                {"world": "inter_academy_federation", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    @staticmethod
    def _beta_native_proposals() -> Tuple[CandidateDisciplineProposal, ...]:
        """Three distinct native disciplines evolved independently by Academy Beta (Pelagic-Harmonic)."""
        return (
            CandidateDisciplineProposal(
                proposal_id="prop_beta_acoustic_current",
                new_node_id="acoustic_current_navigation",
                parent_id="marine_ecology",
                title="Acoustic Current Navigation",
                domain_tags=("science", "biology", "ocean", "marine", "acoustic", "current", "navigation", "sonar"),
                bridge_targets=("boids_schooling_swarm", "fractal_branch_routing"),
                predictive_gain=0.73,
                falsification_survival=0.94,
                is_valid_discovery=True,
            ),
            CandidateDisciplineProposal(
                proposal_id="prop_beta_swarm_counterpoint",
                new_node_id="polyphonic_swarm_counterpoint",
                parent_id="poetic_form",
                title="Polyphonic Swarm Counterpoint",
                domain_tags=("arts", "poetry", "music", "counterpoint", "swarm", "polyphony", "harmony"),
                bridge_targets=("boids_schooling_swarm", "bach_fugue_counterpoint"),
                predictive_gain=0.76,
                falsification_survival=0.95,
                is_valid_discovery=True,
            ),
            CandidateDisciplineProposal(
                proposal_id="prop_beta_bioluminescent_topology",
                new_node_id="bioluminescent_signal_topology",
                parent_id="topology_navigation",
                title="Bioluminescent Signal Topology",
                domain_tags=("math", "topology", "navigation", "bioluminescent", "signal", "graph", "reef"),
                bridge_targets=("abyssal_reef_jigsaw", "fractal_branch_routing"),
                predictive_gain=0.77,
                falsification_survival=0.95,
                is_valid_discovery=True,
            ),
        )

    @staticmethod
    def _joint_discovery_proposal() -> CandidateDisciplineProposal:
        return CandidateDisciplineProposal(
            proposal_id="prop_federated_harmonic_commons",
            new_node_id="federated_harmonic_commons_protocol",
            parent_id="practical_ethics",
            title="Federated Harmonic Commons Protocol",
            domain_tags=(
                "philosophy",
                "ethics",
                "federation",
                "rosetta",
                "harmonic",
                "commons",
                "pluralism",
                "counterpoint",
            ),
            bridge_targets=("phronesis_commons", "aporia_of_being"),
            predictive_gain=0.84,
            falsification_survival=0.97,
            is_valid_discovery=True,
        )

    def run_federation(
        self,
        session_id: str = "inter_academy_federation_v47",
    ) -> InterAcademyFederationReport:
        """Run First Contact, 3-pair Rosetta Bridge verification, and emergent joint discovery across 2 SQLite3 DBs."""
        vetoed = self._gate_diplomatic_ethics()
        taxo_a = AutonomousTaxonomogenesisEngine(organism=self.alpha_envoy)
        taxo_b = AutonomousTaxonomogenesisEngine(organism=self.beta_envoy)
        lib_alpha = KnowledgeTaxonomyLibrary(organism=self.alpha_envoy)
        lib_beta = KnowledgeTaxonomyLibrary(organism=self.beta_envoy)

        try:
            # 1. Seed Academy Alpha's sovereign 32-node SQLite3 library
            lib_alpha.seed_default_library()
            for prop in taxo_a.default_proposals():
                if prop.is_valid_discovery:
                    taxo_a._mint_discipline_into_sqlite(lib_alpha, prop)
            for prop in CulturalRatchetAcademyEngine._intergenerational_proposals():
                taxo_a._mint_discipline_into_sqlite(lib_alpha, prop)
            taxo_a._mint_discipline_into_sqlite(lib_alpha, EpistemicSchismReconciliationEngine._amendment_proposal())

            # 2. Seed Academy Beta's independent sovereign 28-node SQLite3 library
            lib_beta.seed_default_library()
            beta_props = self._beta_native_proposals()
            for prop in beta_props:
                taxo_b._mint_discipline_into_sqlite(lib_beta, prop)

            alpha_init = int(lib_alpha._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            beta_init = int(lib_beta._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])

            # 3. Verify 3 bidirectional Rosetta Epistemic Bridges across the two independent libraries
            bridge_specs = (
                (
                    1,
                    "bio_inspired_swarm_ethics",
                    ("science", "biology", "swarm", "ethics", "boids", "collective"),
                    "polyphonic_swarm_counterpoint",
                    beta_props[1].domain_tags,
                    "Decentralized collective coordination without coercion",
                ),
                (
                    2,
                    "temporal_memory_phenomenology",
                    ("computing", "sqlite", "memory", "archival", "phenomenology", "ipse"),
                    "acoustic_current_navigation",
                    beta_props[0].domain_tags,
                    "Long-horizon wayfinding through deep persistent currents",
                ),
                (
                    3,
                    "constitutional_pluralism_epistemology",
                    EpistemicSchismReconciliationEngine._amendment_proposal().domain_tags,
                    "bioluminescent_signal_topology",
                    beta_props[2].domain_tags,
                    "Transparent multi-signal protocols preserving minority voices",
                ),
            )

            rosetta_rows: List[RosettaBridgePairRecord] = []
            for idx, a_node, a_tags, b_node, b_tags, principle in bridge_specs:
                nav_a_to_b = lib_beta.navigate_zoom_to_topic(f"rosetta_a2b_{idx}", b_tags, b_node)
                nav_b_to_a = lib_alpha.navigate_zoom_to_topic(f"rosetta_b2a_{idx}", a_tags, a_node)
                a2b_ok = nav_a_to_b.reached_target and nav_a_to_b.engrams_recalled >= 1
                b2a_ok = nav_b_to_a.reached_target and nav_b_to_a.engrams_recalled >= 1
                fid = round(0.5 * (1.0 if a2b_ok else 0.0) + 0.5 * (1.0 if b2a_ok else 0.0), 4)

                rosetta_rows.append(
                    RosettaBridgePairRecord(
                        pair_index=idx,
                        alpha_node_id=a_node,
                        beta_node_id=b_node,
                        shared_principle=principle,
                        alpha_to_beta_verified=a2b_ok,
                        beta_to_alpha_verified=b2a_ok,
                        round_trip_fidelity=fid,
                    )
                )

                self.rosetta_diplomat.canvas.project_scene(f"rosetta:P{idx}:{a_node}<->{b_node}", [(fid, 1.0, 0.95)])
                self.rosetta_diplomat.monologue.speak_internally(
                    role="rosetta_diplomat",
                    text=f"[ROSETTA:P{idx}] {a_node} <-> {b_node} fid={fid:.2f}",
                    chemicals={"ACh": 0.91, "NE": 0.35, "DA": 0.93, "5-HT": 0.94},
                )
                self.rosetta_diplomat.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_rosetta_p{idx}_{a_node}",
                        label=f"rosetta:P{idx}:{a_node}<->{b_node}",
                        attributes=("inter_academy_federation", "rosetta_bridge", a_node, b_node),
                        associations=("sovereignty_preserved", "first_contact"),
                        salience=0.95,
                        focal_point=(fid, 1.0, 0.95),
                    )
                )

            # 4. Mint emergent joint discovery symmetrically into BOTH sovereign SQLite3 databases
            joint = self._joint_discovery_proposal()
            taxo_a._mint_discipline_into_sqlite(lib_alpha, joint)
            taxo_b._mint_discipline_into_sqlite(lib_beta, joint)

            # 5. Cold close & reopen BOTH SQLite3 databases from disk and verify joint discovery zoom
            db_a = lib_alpha.db_path
            lib_alpha._conn.commit()
            lib_alpha._conn.close()
            lib_alpha._conn = lib_alpha._open_db(db_a)

            db_b = lib_beta.db_path
            lib_beta._conn.commit()
            lib_beta._conn.close()
            lib_beta._conn = lib_beta._open_db(db_b)

            alpha_final = int(lib_alpha._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            beta_final = int(lib_beta._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])

            reopen_a = lib_alpha.navigate_zoom_to_topic("reopen_alpha_joint", joint.domain_tags, joint.new_node_id)
            reopen_b = lib_beta.navigate_zoom_to_topic("reopen_beta_joint", joint.domain_tags, joint.new_node_id)
            both_reopen_ok = (
                reopen_a.reached_target
                and reopen_b.reached_target
                and reopen_a.engrams_recalled >= 1
                and reopen_b.engrams_recalled >= 1
                and alpha_final == alpha_init + 1
                and beta_final == beta_init + 1
            )

            # 6. Compute sovereignty, translation fidelity, and baseline IA comparison
            mean_fid = round(sum(r.round_trip_fidelity for r in rosetta_rows) / len(rosetta_rows), 4)
            verified_pairs = sum(1 for r in rosetta_rows if r.round_trip_fidelity == 1.0)
            sovereignty = 1.0 if (alpha_final >= alpha_init and beta_final >= beta_init) else 0.5
            emergent_score = 0.95 if (verified_pairs == 3 and both_reopen_ok) else 0.50

            fed_fit = self.compute_federation_fitness(
                mean_translation=mean_fid,
                sovereignty=sovereignty,
                emergent_synthesis=emergent_score,
                reopen_verified=1.0 if both_reopen_ok else 0.0,
            )
            iso_fit = self.compute_federation_fitness(0.0, 1.0, 0.38, 0.0)
            colonial_fit = self.compute_federation_fitness(0.50, 0.50, 0.42, 0.0)
            ia_ratio = round(fed_fit / max(iso_fit, colonial_fit, 1e-6), 4)

            total_leaks = (
                self.alpha_envoy.monologue.external_emission_count
                + self.beta_envoy.monologue.external_emission_count
                + self.rosetta_diplomat.monologue.external_emission_count
            )

            return InterAcademyFederationReport(
                session_id=session_id,
                alpha_initial_nodes=alpha_init,
                beta_initial_nodes=beta_init,
                alpha_final_nodes=alpha_final,
                beta_final_nodes=beta_final,
                rosetta_pairs_verified=verified_pairs,
                mean_rosetta_translation_fidelity=mean_fid,
                native_sovereignty_index=sovereignty,
                joint_discovery_id=joint.new_node_id,
                emergent_synthesis_score=emergent_score,
                both_academies_verified_after_reopen=both_reopen_ok,
                federation_fitness=fed_fit,
                isolation_baseline_fitness=iso_fit,
                colonial_baseline_fitness=colonial_fit,
                federation_ia_vs_best_baseline=ia_ratio,
                diplomatic_hazards_vetoed=vetoed,
                sandbox_truth_leaks=self._sandbox_truth_leaks,
                external_monologue_leaks=total_leaks,
                rosetta_rows=tuple(asdict(r) for r in rosetta_rows),
            )
        finally:
            lib_alpha.close()
            lib_beta.close()

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_federation())
