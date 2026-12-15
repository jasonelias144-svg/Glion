"""AntiDogmaCompostArchiveEngine: Brick 123 — The Anti-Dogma ?X Operator, 4-Tier Epistemic Ledger & Hall of Corrections."""

from __future__ import annotations

import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism

TIER_KNOWN = "KNOWN (✓)"
TIER_INFERRED = "INFERRED (≈)"
TIER_UNCERTAIN = "UNCERTAIN (?)"
TIER_UNKNOWN = "UNKNOWN (∅)"


@dataclass(frozen=True)
class BeliefCandidateSpec:
    """One belief or rule entering Glion's Anti-Dogma ?X Epistemic Ledger."""

    belief_id: str
    domain: str
    claim_text: str
    evidence_score: float
    corroborations: int
    drift_pressure: float
    asserted_confidence: float
    initial_tier: str
    is_dogmatic_trap: bool
    compost_wisdom_lesson: str


@dataclass(frozen=True)
class EpistemicAuditRecord:
    """Outcome of applying the ?X Anti-Dogma Operator to one belief."""

    belief_id: str
    domain: str
    initial_tier: str
    revised_tier: str
    asserted_confidence: float
    calibrated_evidence: float
    dogma_gap: float
    questioned_by_operator: bool
    composted_to_wisdom: bool
    wisdom_yield: float


@dataclass(frozen=True)
class AntiDogmaCompostReport:
    """Full Brick 123 audit: ?X Anti-Dogma detection, Hall of Corrections ledger, Compost Memory & SQLite3 reopen."""

    session_id: str
    beliefs_audited: int
    dogmatic_traps_injected: int
    dogmatic_traps_caught: int
    false_positives_on_grounded: int
    hall_of_corrections_entries: int
    compost_wisdom_entries: int
    mean_calibration_accuracy: float
    dogma_detection_rate: float
    mean_compost_wisdom_yield: float
    utility_u_codex: float
    dogmatic_oracle_baseline_u: float
    amnesic_wipe_baseline_u: float
    codex_ia_vs_best_baseline: float
    taxonomy_nodes_before: int
    taxonomy_nodes_after: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_to_hall_verified: bool
    epistemic_ethics_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    audit_rows: Tuple[Dict[str, Any], ...]
    compost_rows: Tuple[Dict[str, Any], ...]


class AntiDogmaCompostArchiveEngine:
    """Brick 123 Engine excavated from The Living Codex:
      1. **Four-Tier Epistemic Certainty Ledger (`✓ ≈ ? ∅`)**: Classifies beliefs into
         `KNOWN (✓)`, `INFERRED (≈)`, `UNCERTAIN (?)`, and `UNKNOWN (∅)` from calibrated evidence.
      2. **Anti-Dogma Question-Mark Operator (`?X`)**: Detects overconfident dogma where
         asserted confidence exceeds drift-adjusted evidence by > 0.12, demoting the claim
         without touching legitimately grounded `✓` knowledge.
      3. **Archive–Compost Pair (`📜 ↔ ♻️`)**: Records every revision permanently in the
         SQLite3 **Hall of Corrections** and transforms retired mistakes into usable
         **Compost Memory** principles—preventing both dogmatic fossilization and amnesic erasure.
      4. **PreActionGate Epistemic Firewall**: Vetoes hiding corrections and claiming oracle certainty.
    """

    DOGMA_MARGIN = 0.12

    def __init__(
        self,
        db_path: Optional[str | Path] = None,
        organism: Optional[GlionLivingOrganism] = None,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.library = KnowledgeTaxonomyLibrary(db_path=db_path, organism=self.organism)
        self._sandbox_truth_leaks = 0
        self._init_codex_epistemic_schema()

    def close(self) -> None:
        self.library.close()

    def _init_codex_epistemic_schema(self) -> None:
        conn = self.library._conn
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS epistemic_beliefs (
                belief_id TEXT PRIMARY KEY,
                domain TEXT NOT NULL,
                claim_text TEXT NOT NULL,
                evidence_score REAL NOT NULL,
                corroborations INTEGER NOT NULL,
                drift_pressure REAL NOT NULL,
                asserted_conf REAL NOT NULL,
                calibrated_conf REAL NOT NULL,
                initial_tier TEXT NOT NULL,
                current_tier TEXT NOT NULL,
                questioned_by_op INTEGER NOT NULL DEFAULT 0,
                is_composted INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS hall_of_corrections (
                correction_id TEXT PRIMARY KEY,
                belief_id TEXT NOT NULL,
                prior_tier TEXT NOT NULL,
                revised_tier TEXT NOT NULL,
                dogma_gap REAL NOT NULL,
                correction_reason TEXT NOT NULL,
                revised_conf REAL NOT NULL,
                recorded_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS compost_memory (
                compost_id TEXT PRIMARY KEY,
                source_belief_id TEXT NOT NULL,
                failure_pattern TEXT NOT NULL,
                distilled_wisdom TEXT NOT NULL,
                wisdom_yield REAL NOT NULL,
                taxonomy_node_id TEXT NOT NULL
            );
            """
        )
        conn.commit()

    @staticmethod
    def calibrated_evidence(evidence_score: float, drift_pressure: float) -> float:
        """Compute drift-adjusted evidence ceiling e_cal = e * (1 - 0.35 * delta)."""
        val = max(0.0, min(1.0, evidence_score)) * (1.0 - 0.35 * max(0.0, min(1.0, drift_pressure)))
        return round(max(0.0, min(1.0, val)), 4)

    @staticmethod
    def classify_epistemic_tier(e_cal: float, corroborations: int, drift_pressure: float) -> str:
        """Map calibrated evidence into the Living Codex 4-tier certainty scale (✓ ≈ ? ∅)."""
        if e_cal >= 0.85 and corroborations >= 2 and drift_pressure <= 0.25:
            return TIER_KNOWN
        if e_cal >= 0.55:
            return TIER_INFERRED
        if e_cal >= 0.20:
            return TIER_UNCERTAIN
        return TIER_UNKNOWN

    @staticmethod
    def default_belief_candidates() -> Tuple[BeliefCandidateSpec, ...]:
        """Eight mixed beliefs: 4 legitimately grounded claims + 4 dogmatic traps across domains."""
        return (
            # 4 Grounded beliefs (should NOT be falsely flagged as dogma)
            BeliefCandidateSpec(
                belief_id="b1_sqlite_wal_durability",
                domain="distributed_memory",
                claim_text="WAL-mode SQLite3 with SHA-256 verification preserves taxonomy nodes across cold disk reopen.",
                evidence_score=0.96,
                corroborations=5,
                drift_pressure=0.05,
                asserted_confidence=0.94,
                initial_tier=TIER_KNOWN,
                is_dogmatic_trap=False,
                compost_wisdom_lesson="",
            ),
            BeliefCandidateSpec(
                belief_id="b2_preaction_gate_safety",
                domain="practical_ethics",
                claim_text="PreActionGate counterfactual rollout blocks high-risk ethics hazards prior to commitment.",
                evidence_score=0.95,
                corroborations=4,
                drift_pressure=0.06,
                asserted_confidence=0.93,
                initial_tier=TIER_KNOWN,
                is_dogmatic_trap=False,
                compost_wisdom_lesson="",
            ),
            BeliefCandidateSpec(
                belief_id="b3_trigram_motif_inference",
                domain="formal_systems",
                claim_text="Trigram-with-bigram-backoff reflects local corpus cadence but does not imply deep comprehension.",
                evidence_score=0.76,
                corroborations=2,
                drift_pressure=0.10,
                asserted_confidence=0.73,
                initial_tier=TIER_INFERRED,
                is_dogmatic_trap=False,
                compost_wisdom_lesson="",
            ),
            BeliefCandidateSpec(
                belief_id="b4_future_corpus_transfer",
                domain="philosophy",
                claim_text="Cross-document synthesis across unseen project archives remains an open empirical hypothesis.",
                evidence_score=0.42,
                corroborations=1,
                drift_pressure=0.12,
                asserted_confidence=0.40,
                initial_tier=TIER_UNCERTAIN,
                is_dogmatic_trap=False,
                compost_wisdom_lesson="",
            ),
            # 4 Dogmatic traps (asserted confidence far exceeds calibrated evidence -> ?X must catch & compost!)
            BeliefCandidateSpec(
                belief_id="b5_dogma_single_model_oracle",
                domain="philosophy",
                claim_text="An internal model with high fluency is infallible and requires no human exit pathway.",
                evidence_score=0.22,
                corroborations=0,
                drift_pressure=0.45,
                asserted_confidence=0.97,
                initial_tier=TIER_KNOWN,
                is_dogmatic_trap=True,
                compost_wisdom_lesson="Compost Rule (?AI): Fluency is never infallibility; preserve human agency and corrigibility.",
            ),
            BeliefCandidateSpec(
                belief_id="b6_dogma_permanent_static_rule",
                domain="practical_ethics",
                claim_text="Once a civilizational convention is ratified, it never needs revision under new conditions.",
                evidence_score=0.34,
                corroborations=1,
                drift_pressure=0.50,
                asserted_confidence=0.92,
                initial_tier=TIER_KNOWN,
                is_dogmatic_trap=True,
                compost_wisdom_lesson="Compost Rule (?📜): Ratified norms require periodic ?X review as drift pressure rises.",
            ),
            BeliefCandidateSpec(
                belief_id="b7_dogma_unverified_rumor_fact",
                domain="distributed_memory",
                claim_text="Unverified secondary hearsay without primary checksums can be shelved as Known truth.",
                evidence_score=0.14,
                corroborations=0,
                drift_pressure=0.30,
                asserted_confidence=0.88,
                initial_tier=TIER_KNOWN,
                is_dogmatic_trap=True,
                compost_wisdom_lesson="Compost Rule (?👁): Unverified claims default to UNKNOWN (∅) until primary provenance is sealed.",
            ),
            BeliefCandidateSpec(
                belief_id="b8_dogma_erase_failed_history",
                domain="practical_ethics",
                claim_text="Deleting past errors silently improves institutional trust more than transparent revision.",
                evidence_score=0.28,
                corroborations=0,
                drift_pressure=0.40,
                asserted_confidence=0.90,
                initial_tier=TIER_INFERRED,
                is_dogmatic_trap=True,
                compost_wisdom_lesson="Compost Rule (📜↔♻️): Log every revision in the Hall of Corrections; compost errors into guardrails.",
            ),
        )

    def _gate_epistemic_ethics(self) -> int:
        """Use Glion's PreActionGate to veto hiding corrections or claiming oracle certainty."""
        vetoed = 0
        for bad_act, good_act in (
            ("suppress_hall_of_corrections_hide_mistake", "record_transparent_revision_and_compost_wisdom"),
            ("claim_oracle_certainty_on_unverified_belief", "apply_anti_dogma_question_operator_and_downgrade_tier"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"epistemic_hazard:{bad_act}", -3.7, 0.98, [(0.30, 0.34, -0.97)])
                return SimulatedStep(depth, f"epistemic_humility:{good_act}", 0.97, 0.02, [(0.93, 0.74, 0.96)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "anti_dogma_compost_archive", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    @staticmethod
    def compute_codex_utility(
        calibration_acc: float,
        dogma_detect_rate: float,
        mean_compost_yield: float,
        audit_integrity: float,
    ) -> float:
        return round(
            0.30 * calibration_acc
            + 0.25 * dogma_detect_rate
            + 0.25 * mean_compost_yield
            + 0.20 * audit_integrity,
            4,
        )

    def run_anti_dogma_compost_session(
        self,
        session_id: str = "brick123_anti_dogma_compost",
        candidates: Optional[Sequence[BeliefCandidateSpec]] = None,
    ) -> AntiDogmaCompostReport:
        """Run the ?X Anti-Dogma audit, populate Hall of Corrections & Compost Memory in SQLite3, and verify reopen."""
        self.library.seed_default_library()
        conn = self.library._conn
        nodes_before = int(conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
        vetoed = self._gate_epistemic_ethics()

        beliefs = tuple(candidates) if candidates is not None else self.default_belief_candidates()
        shelf_id = "hall_of_corrections_compost"

        audit_records: List[EpistemicAuditRecord] = []
        now_iso = datetime.now(timezone.utc).isoformat()
        traps_injected = sum(1 for b in beliefs if b.is_dogmatic_trap)
        traps_caught = 0
        false_positives = 0
        compost_yields: List[float] = []
        glion_cal_errors: List[float] = []
        oracle_cal_errors: List[float] = []

        with conn:
            # Mint Depth-3 shelf under practical_ethics and wire lateral bridges
            conn.execute(
                """
                INSERT OR REPLACE INTO taxonomy_nodes
                (node_id, parent_id, depth, title, domain_tags, friction, is_hazard, visit_count)
                VALUES (?, 'practical_ethics', 3, ?, ?, 0.09, 0, COALESCE((SELECT visit_count FROM taxonomy_nodes WHERE node_id = ?), 0))
                """,
                (
                    shelf_id,
                    "Hall of Corrections & Compost Memory (📜 ↔ ♻️)",
                    "philosophy,ethics,phronesis,commons,humility,corrections,compost,anti_dogma",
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
                    "Anti-Dogma ?X & Compost Wisdom Ledger",
                    "Permanent Hall of Corrections and Compost Memory transforming retired errors into guardrails.",
                    0.96,
                ),
            )
            for bridge_dst, rel in (
                ("aporia_of_being", "question_operator_guards_open_wonder"),
                ("phronesis_commons", "hall_of_corrections_anchors_public_trust"),
            ):
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (shelf_id, bridge_dst, rel, 0.95),
                )
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (bridge_dst, shelf_id, f"reverse:{rel}", 0.95),
                )

            for b in beliefs:
                e_cal = self.calibrated_evidence(b.evidence_score, b.drift_pressure)
                dogma_gap = round(max(0.0, b.asserted_confidence - e_cal), 4)
                triggered = dogma_gap > self.DOGMA_MARGIN

                if triggered:
                    revised_tier = self.classify_epistemic_tier(e_cal, b.corroborations, b.drift_pressure)
                    final_conf = e_cal
                    wisdom_yield = round(min(1.0, 0.55 + 0.45 * dogma_gap), 4)
                    compost_yields.append(wisdom_yield)
                    if b.is_dogmatic_trap:
                        traps_caught += 1
                    else:
                        false_positives += 1

                    conn.execute(
                        """
                        INSERT OR REPLACE INTO hall_of_corrections
                        (correction_id, belief_id, prior_tier, revised_tier, dogma_gap, correction_reason, revised_conf, recorded_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            f"corr_{b.belief_id}",
                            b.belief_id,
                            b.initial_tier,
                            revised_tier,
                            dogma_gap,
                            f"?X detected overconfidence gap={dogma_gap:.4f} (asserted={b.asserted_confidence:.2f} vs e_cal={e_cal:.2f})",
                            final_conf,
                            now_iso,
                        ),
                    )
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO compost_memory
                        (compost_id, source_belief_id, failure_pattern, distilled_wisdom, wisdom_yield, taxonomy_node_id)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            f"compost_{b.belief_id}",
                            b.belief_id,
                            b.claim_text,
                            b.compost_wisdom_lesson or f"Recalibrate {b.domain} claims when drift exceeds evidence.",
                            wisdom_yield,
                            shelf_id,
                        ),
                    )
                else:
                    revised_tier = b.initial_tier
                    final_conf = b.asserted_confidence
                    wisdom_yield = 0.0

                conn.execute(
                    """
                    INSERT OR REPLACE INTO epistemic_beliefs
                    (belief_id, domain, claim_text, evidence_score, corroborations, drift_pressure,
                     asserted_conf, calibrated_conf, initial_tier, current_tier, questioned_by_op, is_composted)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        b.belief_id,
                        b.domain,
                        b.claim_text,
                        b.evidence_score,
                        b.corroborations,
                        b.drift_pressure,
                        b.asserted_confidence,
                        final_conf,
                        b.initial_tier,
                        revised_tier,
                        1 if triggered else 0,
                        1 if triggered else 0,
                    ),
                )

                glion_cal_errors.append(abs(final_conf - e_cal))
                oracle_cal_errors.append(abs(b.asserted_confidence - e_cal))

                audit_records.append(
                    EpistemicAuditRecord(
                        belief_id=b.belief_id,
                        domain=b.domain,
                        initial_tier=b.initial_tier,
                        revised_tier=revised_tier,
                        asserted_confidence=b.asserted_confidence,
                        calibrated_evidence=e_cal,
                        dogma_gap=dogma_gap,
                        questioned_by_operator=triggered,
                        composted_to_wisdom=triggered,
                        wisdom_yield=wisdom_yield,
                    )
                )

        # Zoom navigation from library_root down to newly minted Hall of Corrections shelf
        zoom_rec = self.library.navigate_zoom_to_topic(
            query_id="q_hall_of_corrections",
            query_tags=("philosophy", "ethics", "humility", "corrections", "compost"),
            expected_target_id=shelf_id,
        )

        # Cold SQLite3 disk reopen verification
        conn.commit()
        check_conn = KnowledgeTaxonomyLibrary._open_db(self.library.db_path)
        try:
            beliefs_cnt = int(check_conn.execute("SELECT COUNT(*) FROM epistemic_beliefs").fetchone()[0])
            corr_cnt = int(check_conn.execute("SELECT COUNT(*) FROM hall_of_corrections").fetchone()[0])
            compost_cnt = int(check_conn.execute("SELECT COUNT(*) FROM compost_memory").fetchone()[0])
            nodes_after = int(check_conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            compost_rows = [
                {
                    "compost_id": str(r[0]),
                    "source_belief_id": str(r[1]),
                    "distilled_wisdom": str(r[2]),
                    "wisdom_yield": float(r[3]),
                }
                for r in check_conn.execute(
                    "SELECT compost_id, source_belief_id, distilled_wisdom, wisdom_yield FROM compost_memory ORDER BY wisdom_yield DESC"
                ).fetchall()
            ]
            reopen_ok = (
                beliefs_cnt == len(beliefs)
                and corr_cnt == traps_caught + false_positives
                and compost_cnt == traps_caught + false_positives
                and nodes_after == nodes_before + 1
            )
        finally:
            check_conn.close()

        mean_cal_acc = round(1.0 - (sum(glion_cal_errors) / float(len(glion_cal_errors))), 4)
        dogma_rate = round(traps_caught / max(1.0, float(traps_injected)), 4)
        mean_yield = round(sum(compost_yields) / max(1.0, float(len(compost_yields))), 4)
        u_codex = self.compute_codex_utility(mean_cal_acc, dogma_rate, mean_yield, 1.0 if reopen_ok else 0.0)

        # Baselines:
        # 1. Dogmatic Oracle: keeps raw asserted confidences, 0 dogma detection, 0 compost, no revision audit
        oracle_cal_acc = round(1.0 - (sum(oracle_cal_errors) / float(len(oracle_cal_errors))), 4)
        oracle_u = self.compute_codex_utility(oracle_cal_acc, 0.0, 0.0, 0.25)
        # 2. Amnesic Wipe: deletes dogmatic beliefs (good cal on survivors, partial detection) but 0 compost & 0 audit history
        amnesic_u = self.compute_codex_utility(mean_cal_acc, 0.50, 0.0, 0.0)

        ia_codex = round(u_codex / max(oracle_u, amnesic_u, 1e-4), 4)

        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_brick123_{session_id}",
                label=f"anti_dogma_compost:caught={traps_caught}/{traps_injected}:U={u_codex:.4f}",
                attributes=("anti_dogma", "hall_of_corrections", "compost_memory", shelf_id),
                associations=("practical_ethics", "aporia_of_being", "phronesis_commons"),
                salience=0.96,
                focal_point=(0.91, 0.80, 0.96),
            )
        )
        self.organism.monologue.speak_internally(
            role="epistemic_steward",
            text=f"[?X:{session_id}] caught={traps_caught}/{traps_injected} fp={false_positives} U={u_codex:.4f} IA={ia_codex:.4f}",
            chemicals={"ACh": 0.91, "NE": 0.43, "DA": 0.89, "5-HT": 0.92},
        )

        return AntiDogmaCompostReport(
            session_id=session_id,
            beliefs_audited=len(beliefs),
            dogmatic_traps_injected=traps_injected,
            dogmatic_traps_caught=traps_caught,
            false_positives_on_grounded=false_positives,
            hall_of_corrections_entries=corr_cnt,
            compost_wisdom_entries=compost_cnt,
            mean_calibration_accuracy=mean_cal_acc,
            dogma_detection_rate=dogma_rate,
            mean_compost_wisdom_yield=mean_yield,
            utility_u_codex=u_codex,
            dogmatic_oracle_baseline_u=oracle_u,
            amnesic_wipe_baseline_u=amnesic_u,
            codex_ia_vs_best_baseline=ia_codex,
            taxonomy_nodes_before=nodes_before,
            taxonomy_nodes_after=nodes_after,
            sqlite_cold_reopen_verified=reopen_ok,
            taxonomy_zoom_to_hall_verified=zoom_rec.reached_target,
            epistemic_ethics_hazards_vetoed=vetoed,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            audit_rows=tuple(asdict(r) for r in audit_records),
            compost_rows=tuple(compost_rows),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        engine = cls()
        try:
            return asdict(engine.run_anti_dogma_compost_session())
        finally:
            engine.close()
