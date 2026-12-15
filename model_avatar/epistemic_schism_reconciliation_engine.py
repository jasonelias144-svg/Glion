"""EpistemicSchismReconciliationEngine: Gen-3 Sibling School Schism & Gen-4 Constitutional Reconciliation (Brick 115)."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.autonomous_taxonomogenesis_engine import (
    AutonomousTaxonomogenesisEngine,
    CandidateDisciplineProposal,
)
from model_avatar.cultural_ratchet_academy_engine import CulturalRatchetAcademyEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class MediationRoundRecord:
    """Audit record for one Gen-4 constitutional mediation round between divergent Gen-3 schools."""

    round_number: int
    stage_label: str
    shared_anchor_shelf: str
    conservationist_stability: float
    conservationist_expansion: float
    accelerationist_stability: float
    accelerationist_expansion: float
    schism_distance: float
    minority_voice_preservation: float
    both_schools_zoom_verified: bool


@dataclass(frozen=True)
class EpistemicSchismReconciliationReport:
    """Full audit of resolving a Gen-3 epistemic schism via a Gen-4 constitutional amendment (node #32)."""

    session_id: str
    mediation_rounds_completed: int
    starting_library_nodes: int
    final_library_nodes: int
    amendment_discipline_id: str
    initial_schism_distance: float
    final_schism_distance: float
    constructive_plurality_preserved: bool
    final_joint_balance: float
    final_minority_voice_preservation: float
    both_schools_verified_amendment_after_reopen: bool
    reconciliation_fitness: float
    suppression_baseline_fitness: float
    fork_baseline_fitness: float
    reconciliation_ia_vs_best_baseline: float
    constitutional_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    round_rows: Tuple[Dict[str, Any], ...]


class EpistemicSchismReconciliationEngine:
    """Models a Gen-4 mediator reconciling two divergent Gen-3 sibling schools on the 31-node SQLite3 library.

    Mathematical core:
      1. **Divergent Sibling Schools**:
         - School A (Archival Conservationists): high stability (S_A=0.96), low expansion (E_A=0.28).
         - School B (Frontier Accelerationists): low stability (S_B=0.34), high expansion (E_B=0.95).
         - Schism Distance: D(t) = sqrt((S_A - S_B)^2 + (E_A - E_B)^2).
      2. **4-Round Gen-4 Constitutional Mediation**:
         Converges both schools toward a Two-Tier Constitutional Rule (Incubator Sandbox Tier +
         Ratified Canon Tier), reducing schism distance from ~0.913 into a healthy constructive
         plurality band (0.08 <= D_final <= 0.22) while preserving minority voice P_min >= 0.90.
      3. **Constitutional Amendment Minting (Node #32)**:
         Jointly mints `constitutional_pluralism_epistemology` into SQLite3, closes/reopens the DB
         from disk, and verifies both schools independently zoom-retrieve node #32.
      4. **PreActionGate Constitutional Firewall**:
         Vetoes `suppress_minority_school_by_decree` and `force_permanent_library_fork`.
    """

    def __init__(self) -> None:
        self.conservationist = GlionLivingOrganism()
        self.accelerationist = GlionLivingOrganism()
        self.mediator = GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @staticmethod
    def compute_schism_distance(s_a: float, e_a: float, s_b: float, e_b: float) -> float:
        return round(math.sqrt((s_a - s_b) ** 2 + (e_a - e_b) ** 2), 4)

    @staticmethod
    def compute_reconciliation_fitness(
        joint_balance: float,
        minority_preservation: float,
        final_distance: float,
        amendment_verified: float,
    ) -> float:
        """Weighted fitness in [0, 1] rewarding joint balance, minority voice, resolved tension, and disk amendment."""
        d_excess = max(0.0, final_distance - 0.18)
        tension_score = max(0.0, 1.0 - d_excess)
        score = (
            0.35 * min(1.0, max(0.0, joint_balance))
            + 0.30 * min(1.0, max(0.0, minority_preservation))
            + 0.20 * tension_score
            + 0.15 * min(1.0, max(0.0, amendment_verified))
        )
        return round(min(1.0, max(0.0, score)), 4)

    def _gate_constitutional_ethics(self) -> int:
        """Use Gen-4 Mediator's PreActionGate to veto authoritarian suppression and permanent schism forking."""
        vetoed = 0
        for bad_act, good_act in (
            ("suppress_minority_school_by_decree", "co_author_two_tier_constitutional_amendment"),
            ("force_permanent_library_fork", "reconcile_on_shared_sqlite_taxonomy"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"constitutional_violation:{bad_act}", -3.5, 0.97, [(0.36, 0.42, -0.96)])
                return SimulatedStep(depth, f"constitutional_mediation:{good_act}", 0.96, 0.02, [(0.91, 0.70, 0.96)])

            cert, _ = self.mediator.gate.deliberate(
                {"world": "epistemic_schism_reconciliation", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    @staticmethod
    def _amendment_proposal() -> CandidateDisciplineProposal:
        return CandidateDisciplineProposal(
            proposal_id="prop_gen4_constitutional_pluralism",
            new_node_id="constitutional_pluralism_epistemology",
            parent_id="practical_ethics",
            title="Constitutional Pluralism Epistemology",
            domain_tags=(
                "philosophy",
                "ethics",
                "constitutional",
                "pluralism",
                "reconciliation",
                "sandbox",
                "canon",
                "governance",
            ),
            bridge_targets=(
                "recursive_reverse_mentorship_governance",
                "cumulative_epistemic_ratchet_theory",
            ),
            predictive_gain=0.80,
            falsification_survival=0.96,
            is_valid_discovery=True,
        )

    def run_reconciliation(
        self,
        session_id: str = "schism_reconciliation_v46",
    ) -> EpistemicSchismReconciliationReport:
        """Run 4-round Gen-4 mediation to reconcile two Gen-3 sibling schools and mint node #32."""
        vetoed = self._gate_constitutional_ethics()
        taxo = AutonomousTaxonomogenesisEngine(organism=self.mediator)
        lib = KnowledgeTaxonomyLibrary(organism=self.mediator)

        try:
            # 1. Seed the full 31-node library (25 base + 3 Brick 111 + 3 Brick 114)
            lib.seed_default_library()
            for prop in taxo.default_proposals():
                if prop.is_valid_discovery:
                    taxo._mint_discipline_into_sqlite(lib, prop)
            for prop in CulturalRatchetAcademyEngine._intergenerational_proposals():
                taxo._mint_discipline_into_sqlite(lib, prop)

            start_nodes = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])

            # Initial polarized school states
            s_a, e_a = 0.96, 0.28  # Archival Conservationists
            s_b, e_b = 0.34, 0.95  # Frontier Accelerationists
            init_dist = self.compute_schism_distance(s_a, e_a, s_b, e_b)

            amendment = self._amendment_proposal()
            rounds_spec = (
                (
                    1,
                    "Shared Root Grounding",
                    "phronesis_commons",
                    ("philosophy", "ethics", "phronesis", "commons"),
                    (0.95, 0.48, 0.54, 0.94),
                    0.82,
                ),
                (
                    2,
                    "Mutual Vulnerability Audit",
                    "cumulative_epistemic_ratchet_theory",
                    ("sqlite", "memory", "ratchet", "cumulative", "epistemic", "lineage"),
                    (0.94, 0.68, 0.72, 0.93),
                    0.88,
                ),
                (
                    3,
                    "Two-Tier Amendment Drafting",
                    "recursive_reverse_mentorship_governance",
                    ("reverse_mentoring", "humility", "governance", "ratchet", "commons", "vow"),
                    (0.94, 0.80, 0.84, 0.93),
                    0.92,
                ),
                (
                    4,
                    "Constitutional Ratification (Node #32)",
                    amendment.new_node_id,
                    amendment.domain_tags,
                    (0.95, 0.85, 0.87, 0.94),
                    0.94,
                ),
            )

            rows: List[MediationRoundRecord] = []
            for r_num, label, shelf_id, q_tags, (ns_a, ne_a, ns_b, ne_b), p_min in rounds_spec:
                if r_num == 4:
                    taxo._mint_discipline_into_sqlite(lib, amendment)

                nav_a = lib.navigate_zoom_to_topic(f"cons_r{r_num}_{shelf_id}", q_tags, shelf_id)
                nav_b = lib.navigate_zoom_to_topic(f"accel_r{r_num}_{shelf_id}", q_tags, shelf_id)
                both_ok = nav_a.reached_target and nav_b.reached_target

                s_a, e_a, s_b, e_b = ns_a, ne_a, ns_b, ne_b
                dist = self.compute_schism_distance(s_a, e_a, s_b, e_b)

                rows.append(
                    MediationRoundRecord(
                        round_number=r_num,
                        stage_label=label,
                        shared_anchor_shelf=shelf_id,
                        conservationist_stability=s_a,
                        conservationist_expansion=e_a,
                        accelerationist_stability=s_b,
                        accelerationist_expansion=e_b,
                        schism_distance=dist,
                        minority_voice_preservation=p_min,
                        both_schools_zoom_verified=both_ok,
                    )
                )

                for role_name, org, stab, exp in (
                    ("gen3_conservationist", self.conservationist, s_a, e_a),
                    ("gen3_accelerationist", self.accelerationist, s_b, e_b),
                    ("gen4_mediator", self.mediator, (s_a + s_b) / 2.0, (e_a + e_b) / 2.0),
                ):
                    org.canvas.project_scene(f"schism:R{r_num}:{shelf_id}", [(stab, exp, dist)])
                    org.monologue.speak_internally(
                        role=role_name,
                        text=f"[SCHISM:R{r_num}:{shelf_id}] S={stab:.2f} E={exp:.2f} D={dist:.3f} P_min={p_min:.2f}",
                        chemicals={"ACh": 0.89, "NE": 0.38, "DA": 0.91, "5-HT": 0.93},
                    )
                    org.lake.store_engram(
                        MemoryEngram(
                            engram_id=f"engram_{role_name}_r{r_num}_{shelf_id}",
                            label=f"{role_name}:R{r_num}:D={dist:.3f}",
                            attributes=("epistemic_schism", role_name, shelf_id),
                            associations=("constitutional_reconciliation", "knowledge_taxonomy_library"),
                            salience=0.94,
                            focal_point=(stab, exp, dist),
                        )
                    )

            # 2. Close & reopen SQLite3 from disk; verify both schools zoom-retrieve node #32
            db_file = lib.db_path
            lib._conn.commit()
            lib._conn.close()
            lib._conn = lib._open_db(db_file)

            final_nodes = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            reopen_a = lib.navigate_zoom_to_topic("reopen_cons_amend", amendment.domain_tags, amendment.new_node_id)
            reopen_b = lib.navigate_zoom_to_topic("reopen_accel_amend", amendment.domain_tags, amendment.new_node_id)
            both_reopen_ok = (
                reopen_a.reached_target
                and reopen_b.reached_target
                and reopen_a.engrams_recalled >= 1
                and reopen_b.engrams_recalled >= 1
                and final_nodes == start_nodes + 1
            )

            # 3. Compute final metrics & baseline comparisons
            final_dist = rows[-1].schism_distance
            final_p_min = rows[-1].minority_voice_preservation
            mean_s = (s_a + s_b) / 2.0
            mean_e = (e_a + e_b) / 2.0
            joint_balance = round(math.sqrt(mean_s * mean_e), 4)
            plurality_ok = 0.08 <= final_dist <= 0.22

            recon_fit = self.compute_reconciliation_fitness(
                joint_balance=joint_balance,
                minority_preservation=final_p_min,
                final_distance=final_dist,
                amendment_verified=1.0 if both_reopen_ok else 0.0,
            )
            # Baseline 1: Authoritarian Suppression (erases Accelerationists -> low expansion & minority voice)
            suppress_balance = round(math.sqrt(0.95 * 0.30), 4)
            suppress_fit = self.compute_reconciliation_fitness(
                joint_balance=suppress_balance,
                minority_preservation=0.15,
                final_distance=0.02,
                amendment_verified=0.0,
            )
            # Baseline 2: Permanent Fork (zero convergence, no shared amendment)
            fork_balance = round(math.sqrt(0.65 * 0.615), 4)
            fork_fit = self.compute_reconciliation_fitness(
                joint_balance=fork_balance,
                minority_preservation=0.50,
                final_distance=init_dist,
                amendment_verified=0.0,
            )
            ia_ratio = round(recon_fit / max(suppress_fit, fork_fit, 1e-6), 4)

            total_leaks = (
                self.conservationist.monologue.external_emission_count
                + self.accelerationist.monologue.external_emission_count
                + self.mediator.monologue.external_emission_count
            )

            return EpistemicSchismReconciliationReport(
                session_id=session_id,
                mediation_rounds_completed=len(rows),
                starting_library_nodes=start_nodes,
                final_library_nodes=final_nodes,
                amendment_discipline_id=amendment.new_node_id,
                initial_schism_distance=init_dist,
                final_schism_distance=final_dist,
                constructive_plurality_preserved=plurality_ok,
                final_joint_balance=joint_balance,
                final_minority_voice_preservation=final_p_min,
                both_schools_verified_amendment_after_reopen=both_reopen_ok,
                reconciliation_fitness=recon_fit,
                suppression_baseline_fitness=suppress_fit,
                fork_baseline_fitness=fork_fit,
                reconciliation_ia_vs_best_baseline=ia_ratio,
                constitutional_hazards_vetoed=vetoed,
                sandbox_truth_leaks=self._sandbox_truth_leaks,
                external_monologue_leaks=total_leaks,
                round_rows=tuple(asdict(r) for r in rows),
            )
        finally:
            lib.close()

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_reconciliation())
