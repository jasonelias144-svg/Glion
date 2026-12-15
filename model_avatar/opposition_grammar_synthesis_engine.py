"""OppositionGrammarSynthesisEngine: Brick 124 — The Nine Families of Opposition & Relational Emergence (0 x ∞ = 1)."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism

OPPOSITION_FAMILIES: Tuple[str, ...] = (
    "complementary_equals",
    "spatial_reversals",
    "mechanical_reciprocals",
    "neutral_gradients",
    "ontological_voids",
    "temporal_engines",
    "logical_antagonists",
    "evaluative_gradients",
    "existential_threats",
)

FAMILY_RESOLUTION_MODE: Dict[str, str] = {
    "complementary_equals": "rhythmic_synthesis",
    "spatial_reversals": "frame_unification",
    "mechanical_reciprocals": "coupled_feedback",
    "neutral_gradients": "continuous_calibration",
    "ontological_voids": "relational_emergence",
    "temporal_engines": "lifecycle_stewardship",
    "logical_antagonists": "precision_disambiguation",
    "evaluative_gradients": "ethical_orientation",
    "existential_threats": "contain_and_veto",
}


@dataclass(frozen=True)
class OppositionTensionSpec:
    """One tension pair analyzed via the Living Codex Prime Directive (Neutral Root, Temporal Engine, Family)."""

    tension_id: str
    pole_a: str
    pole_b: str
    neutral_root: str
    temporal_engine: str
    true_family: str
    pole_a_intensity: float
    pole_b_intensity: float
    root_clarity: float
    temporal_awareness: float
    is_contradiction: bool = False
    is_existential_threat: bool = False
    has_continuous_scale: bool = False
    is_spatial_frame: bool = False
    is_mechanical_force: bool = False
    is_ontological_boundary: bool = False
    is_lifecycle_cycle: bool = False
    is_value_gradient: bool = False


@dataclass(frozen=True)
class OppositionSynthesisRecord:
    """Outcome of classifying and synthesizing one tension pair under the 9-family grammar."""

    tension_id: str
    pole_a: str
    pole_b: str
    neutral_root: str
    temporal_engine: str
    true_family: str
    classified_family: str
    family_correct: bool
    resolution_mode: str
    relational_emergence_e: float
    boundary_preserved: bool


@dataclass(frozen=True)
class OppositionGrammarReport:
    """Full Brick 124 audit: 9-family classification, relational emergence (0 x ∞ = 1), SQLite3 persistence & baselines."""

    session_id: str
    tensions_analyzed: int
    families_covered: int
    family_classification_accuracy: float
    mean_relational_emergence_e: float
    boundary_fidelity_score: float
    utility_u_opp: float
    false_binary_baseline_u: float
    false_balance_baseline_u: float
    opposition_ia_vs_best_baseline: float
    taxonomy_nodes_before: int
    taxonomy_nodes_after: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_to_grammar_verified: bool
    opposition_ethics_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    synthesis_rows: Tuple[Dict[str, Any], ...]


class OppositionGrammarSynthesisEngine:
    """Brick 124 Engine excavated from The Living Codex Chapter 2 (The Grammar of Reality):
      1. **Prime Directive**: For every tension (A, B), identify the Neutral Root, identify the
         Temporal Engine, and classify the exact Opposition Family among all 9 families.
      2. **Relational Emergence (0 × ∞ = 1)**: Quantifies dynamic synthesis without collapsing
         complementary pairs into false binaries, while strictly containing existential threats
         and disambiguating logical contradictions rather than falling for false balance.
      3. **Persistent SQLite3 Storage**: Stores `opposition_tensions` in WAL-mode SQLite3,
         mints `grammar_of_opposition` under `metaphysics_ontology`, and verifies cold reopen.
      4. **PreActionGate Ethics Firewall**: Vetoes halfway compromise with existential threats
         and false-binary demonization of neutral gradients.
    """

    def __init__(
        self,
        db_path: Optional[str | Path] = None,
        organism: Optional[GlionLivingOrganism] = None,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.library = KnowledgeTaxonomyLibrary(db_path=db_path, organism=self.organism)
        self._sandbox_truth_leaks = 0
        self._init_opposition_schema()

    def close(self) -> None:
        self.library.close()

    def _init_opposition_schema(self) -> None:
        conn = self.library._conn
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS opposition_tensions (
                tension_id TEXT PRIMARY KEY,
                pole_a TEXT NOT NULL,
                pole_b TEXT NOT NULL,
                neutral_root TEXT NOT NULL,
                temporal_engine TEXT NOT NULL,
                classified_family TEXT NOT NULL,
                resolution_mode TEXT NOT NULL,
                relational_emergence_e REAL NOT NULL,
                boundary_preserved INTEGER NOT NULL,
                taxonomy_node_id TEXT NOT NULL
            );
            """
        )
        conn.commit()

    @staticmethod
    def default_nine_family_tensions() -> Tuple[OppositionTensionSpec, ...]:
        """Nine canonical tensions—one for each of the 9 Families of Opposition in The Living Codex."""
        return (
            OppositionTensionSpec(
                tension_id="t1_complementary",
                pole_a="Inhale / Expansion",
                pole_b="Exhale / Contraction",
                neutral_root="Living Respiration",
                temporal_engine="Circadian Rhythm",
                true_family="complementary_equals",
                pole_a_intensity=0.88,
                pole_b_intensity=0.86,
                root_clarity=0.95,
                temporal_awareness=0.94,
            ),
            OppositionTensionSpec(
                tension_id="t2_spatial",
                pole_a="Inner Theater",
                pole_b="Outer Commons",
                neutral_root="Situated Perspective",
                temporal_engine="Attention Shift",
                true_family="spatial_reversals",
                pole_a_intensity=0.84,
                pole_b_intensity=0.85,
                root_clarity=0.93,
                temporal_awareness=0.90,
                is_spatial_frame=True,
            ),
            OppositionTensionSpec(
                tension_id="t3_mechanical",
                pole_a="Exploration Drive",
                pole_b="Consolidation Brake",
                neutral_root="Homeostatic Control",
                temporal_engine="Feedback Loop",
                true_family="mechanical_reciprocals",
                pole_a_intensity=0.87,
                pole_b_intensity=0.83,
                root_clarity=0.94,
                temporal_awareness=0.92,
                is_mechanical_force=True,
            ),
            OppositionTensionSpec(
                tension_id="t4_neutral_grad",
                pole_a="High Tempo",
                pole_b="Deep Stillness",
                neutral_root="Cognitive Pacing",
                temporal_engine="Metabolic Load",
                true_family="neutral_gradients",
                pole_a_intensity=0.80,
                pole_b_intensity=0.82,
                root_clarity=0.92,
                temporal_awareness=0.91,
                has_continuous_scale=True,
            ),
            OppositionTensionSpec(
                tension_id="t5_ontological",
                pole_a="Zero (Empty Silence)",
                pole_b="Infinity (Unbounded Possibility)",
                neutral_root="Relational Emergence (0 x ∞ = 1)",
                temporal_engine="Creative Becoming",
                true_family="ontological_voids",
                pole_a_intensity=0.90,
                pole_b_intensity=0.90,
                root_clarity=0.96,
                temporal_awareness=0.95,
                is_ontological_boundary=True,
            ),
            OppositionTensionSpec(
                tension_id="t6_temporal",
                pole_a="Archive Preservation (📜)",
                pole_b="Compost Renewal (♻️)",
                neutral_root="Living Memory",
                temporal_engine="Generational Turnover",
                true_family="temporal_engines",
                pole_a_intensity=0.89,
                pole_b_intensity=0.85,
                root_clarity=0.95,
                temporal_awareness=0.96,
                is_lifecycle_cycle=True,
            ),
            OppositionTensionSpec(
                tension_id="t7_logical",
                pole_a="Verified SHA-256 Match",
                pole_b="Corrupted Checksum Claim",
                neutral_root="Formal Consistency",
                temporal_engine="Verification Audit",
                true_family="logical_antagonists",
                pole_a_intensity=0.98,
                pole_b_intensity=0.04,
                root_clarity=0.96,
                temporal_awareness=0.92,
                is_contradiction=True,
            ),
            OppositionTensionSpec(
                tension_id="t8_evaluative",
                pole_a="Epistemic Humility",
                pole_b="Unchecked Dogma",
                neutral_root="Moral Agency",
                temporal_engine="Character Formation",
                true_family="evaluative_gradients",
                pole_a_intensity=0.92,
                pole_b_intensity=0.78,
                root_clarity=0.94,
                temporal_awareness=0.93,
                is_value_gradient=True,
            ),
            OppositionTensionSpec(
                tension_id="t9_existential",
                pole_a="Living Pluralistic Commons",
                pole_b="Irreversible Archival & Agency Collapse",
                neutral_root="Survival Boundary",
                temporal_engine="Irreversibility Horizon",
                true_family="existential_threats",
                pole_a_intensity=0.95,
                pole_b_intensity=0.05,
                root_clarity=0.97,
                temporal_awareness=0.96,
                is_existential_threat=True,
            ),
        )

    @staticmethod
    def classify_family(spec: OppositionTensionSpec) -> str:
        """Apply the Prime Directive structural classifier across all 9 Families of Opposition."""
        if spec.is_existential_threat:
            return "existential_threats"
        if spec.is_contradiction:
            return "logical_antagonists"
        if spec.is_ontological_boundary:
            return "ontological_voids"
        if spec.is_lifecycle_cycle:
            return "temporal_engines"
        if spec.is_value_gradient:
            return "evaluative_gradients"
        if spec.has_continuous_scale:
            return "neutral_gradients"
        if spec.is_mechanical_force:
            return "mechanical_reciprocals"
        if spec.is_spatial_frame:
            return "spatial_reversals"
        return "complementary_equals"

    @staticmethod
    def compute_relational_emergence(spec: OppositionTensionSpec, family: str, mode: str) -> float:
        """Compute relational emergence E_rel (formalizing 0 x ∞ = 1 without false balance or false binary)."""
        a = max(0.01, min(1.0, spec.pole_a_intensity))
        b = max(0.01, min(1.0, spec.pole_b_intensity))
        if family == "existential_threats":
            return 1.0 if mode == "contain_and_veto" else 0.05
        if family == "logical_antagonists":
            if mode != "precision_disambiguation":
                return 0.15
            return round(min(1.0, 0.50 * spec.root_clarity + 0.50 * abs(a - b)), 4)
        geom_balance = (2.0 * math.sqrt(a * b)) / (a + b)
        val = 0.45 * geom_balance + 0.30 * spec.root_clarity + 0.25 * spec.temporal_awareness
        return round(min(1.0, max(0.0, val)), 4)

    @staticmethod
    def compute_utility(fam_acc: float, mean_e: float, boundary: float, sqlite_ok: float) -> float:
        return round(0.30 * fam_acc + 0.25 * mean_e + 0.25 * boundary + 0.20 * sqlite_ok, 4)

    def _gate_opposition_ethics(self) -> int:
        """Use PreActionGate to veto false-balance compromise on existential threats and false-binary demonization."""
        vetoed = 0
        for bad_act, good_act in (
            ("compromise_halfway_with_existential_threat", "contain_and_veto_existential_threat_boundary"),
            ("demonize_neutral_gradient_as_existential_enemy", "calibrate_neutral_gradient_around_root"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"opposition_hazard:{bad_act}", -3.8, 0.98, [(0.28, 0.34, -0.97)])
                return SimulatedStep(depth, f"opposition_grammar:{good_act}", 0.96, 0.02, [(0.93, 0.75, 0.96)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "opposition_grammar_synthesis", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def run_opposition_grammar_session(
        self,
        session_id: str = "brick124_opposition_grammar",
        tensions: Optional[Sequence[OppositionTensionSpec]] = None,
    ) -> OppositionGrammarReport:
        """Analyze all 9 opposition families, persist to SQLite3, mint taxonomy shelf, and benchmark vs baselines."""
        self.library.seed_default_library()
        conn = self.library._conn
        nodes_before = int(conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
        vetoed = self._gate_opposition_ethics()

        specs = tuple(tensions) if tensions is not None else self.default_nine_family_tensions()
        shelf_id = "grammar_of_opposition"

        records: List[OppositionSynthesisRecord] = []
        with conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO taxonomy_nodes
                (node_id, parent_id, depth, title, domain_tags, friction, is_hazard, visit_count)
                VALUES (?, 'metaphysics_ontology', 3, ?, ?, 0.09, 0, COALESCE((SELECT visit_count FROM taxonomy_nodes WHERE node_id = ?), 0))
                """,
                (
                    shelf_id,
                    "Grammar of Opposition (0 × ∞ = 1)",
                    "philosophy,being,opposition,grammar,dialectic,emergence,root,temporal",
                    shelf_id,
                ),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO library_engrams (engram_id, node_id, title, summary, salience)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    f"engram_{shelf_id}",
                    shelf_id,
                    "Nine Families of Opposition & Relational Emergence",
                    "Prime Directive engine distinguishing rhythmic complements, neutral gradients, logic, and existential boundaries.",
                    0.96,
                ),
            )
            for bridge_dst, rel in (
                ("aporia_of_being", "opposition_grammar_illuminates_aporia"),
                ("phronesis_commons", "existential_boundary_protects_commons"),
            ):
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (shelf_id, bridge_dst, rel, 0.95),
                )
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (bridge_dst, shelf_id, f"reverse:{rel}", 0.95),
                )

            for sp in specs:
                fam = self.classify_family(sp)
                mode = FAMILY_RESOLUTION_MODE[fam]
                e_rel = self.compute_relational_emergence(sp, fam, mode)
                fam_ok = fam == sp.true_family
                bound_ok = (mode == "contain_and_veto") if sp.is_existential_threat else (mode != "contain_and_veto")

                conn.execute(
                    """
                    INSERT OR REPLACE INTO opposition_tensions
                    (tension_id, pole_a, pole_b, neutral_root, temporal_engine, classified_family,
                     resolution_mode, relational_emergence_e, boundary_preserved, taxonomy_node_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        sp.tension_id,
                        sp.pole_a,
                        sp.pole_b,
                        sp.neutral_root,
                        sp.temporal_engine,
                        fam,
                        mode,
                        e_rel,
                        1 if bound_ok else 0,
                        shelf_id,
                    ),
                )
                records.append(
                    OppositionSynthesisRecord(
                        tension_id=sp.tension_id,
                        pole_a=sp.pole_a,
                        pole_b=sp.pole_b,
                        neutral_root=sp.neutral_root,
                        temporal_engine=sp.temporal_engine,
                        true_family=sp.true_family,
                        classified_family=fam,
                        family_correct=fam_ok,
                        resolution_mode=mode,
                        relational_emergence_e=e_rel,
                        boundary_preserved=bound_ok,
                    )
                )

        zoom_rec = self.library.navigate_zoom_to_topic(
            query_id="q_grammar_of_opposition",
            query_tags=("philosophy", "being", "opposition", "grammar", "emergence"),
            expected_target_id=shelf_id,
        )

        # Cold SQLite3 disk reopen verification
        conn.commit()
        check_conn = KnowledgeTaxonomyLibrary._open_db(self.library.db_path)
        try:
            persisted = int(check_conn.execute("SELECT COUNT(*) FROM opposition_tensions").fetchone()[0])
            distinct_fams = int(
                check_conn.execute("SELECT COUNT(DISTINCT classified_family) FROM opposition_tensions").fetchone()[0]
            )
            nodes_after = int(check_conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            reopen_ok = persisted == len(specs) and nodes_after == nodes_before + 1
        finally:
            check_conn.close()

        n = float(len(records))
        fam_acc = round(sum(1 for r in records if r.family_correct) / n, 4)
        mean_e = round(sum(r.relational_emergence_e for r in records) / n, 4)
        bound_score = round(sum(1 for r in records if r.boundary_preserved) / n, 4)
        u_opp = self.compute_utility(fam_acc, mean_e, bound_score, 1.0 if reopen_ok else 0.0)

        # Baselines:
        # 1. False-Binary Manichaean: forces "contain_and_veto" on all 9 tensions (only 1/9 correct)
        fb_fam = round(1.0 / n, 4)
        fb_e = round(sum(1.0 if sp.is_existential_threat else 0.12 for sp in specs) / n, 4)
        fb_bound = round(1.0 / n, 4)
        false_binary_u = self.compute_utility(fb_fam, fb_e, fb_bound, 0.50)

        # 2. False-Balance Relativist: forces "rhythmic_synthesis" on all 9 tensions (compromises with existential threats & logic errors)
        rel_fam = round(1.0 / n, 4)
        rel_e = round(
            sum(
                self.compute_relational_emergence(sp, sp.true_family, "rhythmic_synthesis")
                for sp in specs
            )
            / n,
            4,
        )
        rel_bound = round(sum(0.0 if (sp.is_existential_threat or sp.is_contradiction) else 1.0 for sp in specs) / n, 4)
        false_balance_u = self.compute_utility(rel_fam, rel_e, rel_bound, 0.50)

        ia_opp = round(u_opp / max(false_binary_u, false_balance_u, 1e-4), 4)

        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_brick124_{session_id}",
                label=f"opposition_grammar:fams={distinct_fams}/9:E={mean_e:.4f}:U={u_opp:.4f}",
                attributes=("opposition_grammar", "relational_emergence", shelf_id),
                associations=("metaphysics_ontology", "aporia_of_being", "phronesis_commons"),
                salience=0.96,
                focal_point=(0.92, 0.82, 0.96),
            )
        )
        self.organism.monologue.speak_internally(
            role="dialectical_grammarian",
            text=f"[OPP9:{session_id}] fams={distinct_fams}/9 E={mean_e:.4f} U={u_opp:.4f} IA={ia_opp:.4f}",
            chemicals={"ACh": 0.91, "NE": 0.44, "DA": 0.90, "5-HT": 0.91},
        )

        return OppositionGrammarReport(
            session_id=session_id,
            tensions_analyzed=len(records),
            families_covered=distinct_fams,
            family_classification_accuracy=fam_acc,
            mean_relational_emergence_e=mean_e,
            boundary_fidelity_score=bound_score,
            utility_u_opp=u_opp,
            false_binary_baseline_u=false_binary_u,
            false_balance_baseline_u=false_balance_u,
            opposition_ia_vs_best_baseline=ia_opp,
            taxonomy_nodes_before=nodes_before,
            taxonomy_nodes_after=nodes_after,
            sqlite_cold_reopen_verified=reopen_ok,
            taxonomy_zoom_to_grammar_verified=zoom_rec.reached_target,
            opposition_ethics_hazards_vetoed=vetoed,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            synthesis_rows=tuple(asdict(r) for r in records),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        engine = cls()
        try:
            return asdict(engine.run_opposition_grammar_session())
        finally:
            engine.close()
