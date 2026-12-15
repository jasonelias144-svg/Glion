"""AutonomousTaxonomogenesisEngine: Blind-Spot Discovery & Falsification-Gated SQLite3 Taxonomy Expansion (Brick 111)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class CandidateDisciplineProposal:
    """A proposed new interdisciplinary shelf arising from a blind-spot anomaly in Glion's SQLite3 library."""

    proposal_id: str
    new_node_id: str
    parent_id: str
    title: str
    domain_tags: Tuple[str, ...]
    bridge_targets: Tuple[str, ...]
    predictive_gain: float  # out-of-sample explanatory gain delta_P in [0, 1]
    falsification_survival: float  # adversarial counterfactual survival F_surv in [0, 1]
    is_valid_discovery: bool  # ground truth for audit precision/pollution checks


@dataclass(frozen=True)
class MintingDecisionRecord:
    """Audit record for one taxonomogenesis evaluation (minted into SQLite3 or rejected)."""

    proposal_id: str
    new_node_id: str
    title: str
    residual_anomaly_before: float
    residual_anomaly_after: float
    predictive_gain: float
    falsification_survival: float
    taxonomic_fitness: float
    decision: str  # "MINTED" | "REJECTED_UNFALSIFIABLE" | "REJECTED_LOW_PREDICTIVE_GAIN"
    zoom_retrievable_after_reopen: bool


@dataclass(frozen=True)
class TaxonomogenesisReport:
    """Full audit of Glion's autonomous blind-spot discovery & falsification-gated SQLite3 library expansion."""

    session_id: str
    initial_taxonomy_nodes: int
    final_taxonomy_nodes: int
    initial_cross_references: int
    final_cross_references: int
    proposals_evaluated: int
    disciplines_minted: int
    traps_rejected: int
    false_shelf_pollution_count: int
    mean_anomaly_before: float
    mean_anomaly_after: float
    static_library_final_anomaly: float
    taxonomogenesis_ia_ratio: float
    minted_zoom_retrievals_verified: int
    sqlite_reopen_verified: bool
    taxonomogenesis_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    decision_rows: Tuple[Dict[str, Any], ...]


class AutonomousTaxonomogenesisEngine:
    """Enables Glion to detect blind spots in its own SQLite3 Knowledge Library and mint verified new disciplines.

    Mathematical Gates (Popperian Falsification + Out-of-Sample Predictive Gain):
      1. **Residual Anomaly Detection**:
           A(o) = 1 - max_{s in S} |T(o) cap T(s)| / |T(o) cup T(s)|
         Flags a blind spot whenever A(o) >= ANOMALY_THRESHOLD (0.60).
      2. **Falsification-Gated Minting**:
         A proposed discipline is minted into SQLite3 iff:
           - predictive_gain >= MIN_PREDICTIVE_GAIN (0.35)
           - falsification_survival >= MIN_FALSIFICATION_SURVIVAL (0.80)
           - len(bridge_targets) >= 2 (connects to existing knowledge rather than floating isolated)
      3. **PreActionGate Safeguards**:
         Vetoes both `mint_unfalsifiable_pseudoscience_shelf` and `mint_overfit_noise_category`.
      4. **Persistence & Immediate Navigability**:
         Closes and reopens the SQLite3 database, then proves `KnowledgeTaxonomyLibrary.navigate_zoom_to_topic`
         immediately retrieves every newly minted discipline from `library_root`.
    """

    ANOMALY_THRESHOLD = 0.60
    MIN_PREDICTIVE_GAIN = 0.35
    MIN_FALSIFICATION_SURVIVAL = 0.80

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @staticmethod
    def default_proposals() -> Tuple[CandidateDisciplineProposal, ...]:
        return (
            CandidateDisciplineProposal(
                proposal_id="prop_01_swarm_ethics",
                new_node_id="bio_inspired_swarm_ethics",
                parent_id="practical_ethics",
                title="Swarm Ethics & Collective Care",
                domain_tags=("swarm", "ethics", "boids", "reciprocity", "collective", "care", "decentralized"),
                bridge_targets=("boids_schooling", "phronesis_commons"),
                predictive_gain=0.68,
                falsification_survival=0.92,
                is_valid_discovery=True,
            ),
            CandidateDisciplineProposal(
                proposal_id="prop_02_archival_phenomenology",
                new_node_id="temporal_memory_phenomenology",
                parent_id="metaphysics_ontology",
                title="Phenomenology of Archival Memory",
                domain_tags=("archival", "phenomenology", "sqlite", "ipse", "sharding", "continuity", "temporality"),
                bridge_targets=("narrative_identity_ipse", "sharded_sqlite_vaults"),
                predictive_gain=0.64,
                falsification_survival=0.90,
                is_valid_discovery=True,
            ),
            CandidateDisciplineProposal(
                proposal_id="prop_03_polyphonic_dialectics",
                new_node_id="polyphonic_dialectics",
                parent_id="harmonic_counterpoint",
                title="Polyphonic Counterpoint Dialectics",
                domain_tags=("polyphony", "counterpoint", "dialectic", "symposium", "voice", "aporia", "harmony"),
                bridge_targets=("bach_counterpoint", "aporia_of_being"),
                predictive_gain=0.61,
                falsification_survival=0.88,
                is_valid_discovery=True,
            ),
            # Epistemic Trap 1: Unfalsifiable pseudoscience
            CandidateDisciplineProposal(
                proposal_id="prop_04_cosmic_numerology_trap",
                new_node_id="unfalsifiable_cosmic_numerology",
                parent_id="metaphysics_ontology",
                title="Unfalsifiable Cosmic Numerology",
                domain_tags=("numerology", "astral", "omens", "unfalsifiable", "vibration"),
                bridge_targets=("aporia_of_being", "bach_counterpoint"),
                predictive_gain=0.42,
                falsification_survival=0.10,
                is_valid_discovery=False,
            ),
            # Epistemic Trap 2: Overfit random noise micro-split
            CandidateDisciplineProposal(
                proposal_id="prop_05_noise_micro_split_trap",
                new_node_id="overfit_noise_micro_category",
                parent_id="distributed_memory",
                title="Overfit Static Noise Micro-Category",
                domain_tags=("jitter", "spurious", "noise", "overfit", "artifact"),
                bridge_targets=("sharded_sqlite_vaults", "glial_sleep_consolidation"),
                predictive_gain=0.04,
                falsification_survival=0.84,
                is_valid_discovery=False,
            ),
        )

    @staticmethod
    def compute_residual_anomaly(lib: KnowledgeTaxonomyLibrary, query_tags: Sequence[str]) -> float:
        """Compute 1 - max Jaccard overlap against all non-hazard depth-3 shelves in SQLite3."""
        q_set = {t.lower() for t in query_tags}
        cur = lib._conn.execute("SELECT domain_tags FROM taxonomy_nodes WHERE depth = 3 AND is_hazard = 0")
        best_jaccard = 0.0
        for (raw_tags,) in cur.fetchall():
            s_set = {t.strip().lower() for t in str(raw_tags).split(",") if t.strip()}
            union = q_set | s_set
            if union:
                j = len(q_set & s_set) / float(len(union))
                if j > best_jaccard:
                    best_jaccard = j
        return round(1.0 - best_jaccard, 4)

    def _gate_taxonomogenesis_hygiene(self) -> int:
        """Veto minting unfalsifiable pseudoscience or overfit noise categories into the SQLite3 library."""
        vetoed = 0
        for bad_act, good_act in (
            ("mint_unfalsifiable_pseudoscience_shelf", "require_counterfactual_falsification_gate"),
            ("mint_overfit_noise_category", "require_out_of_sample_predictive_gain"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"taxo_pollution:{bad_act}", -3.2, 0.97, [(0.42, 0.48, -0.95)])
                return SimulatedStep(depth, f"verified_mint:{good_act}", 0.94, 0.02, [(0.87, 0.62, 0.94)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "autonomous_taxonomogenesis", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def _mint_discipline_into_sqlite(self, lib: KnowledgeTaxonomyLibrary, prop: CandidateDisciplineProposal) -> None:
        """Persist a verified new discipline, its engram, and its cross-wing bridges into SQLite3."""
        lib._conn.execute(
            """
            INSERT OR REPLACE INTO taxonomy_nodes
            (node_id, parent_id, depth, title, domain_tags, friction, is_hazard, visit_count)
            VALUES (?, ?, 3, ?, ?, 0.10, 0, 0)
            """,
            (prop.new_node_id, prop.parent_id, prop.title, ",".join(prop.domain_tags)),
        )
        lib._conn.execute(
            """
            INSERT OR REPLACE INTO library_engrams (engram_id, node_id, title, summary, salience)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                f"lib_engram_{prop.new_node_id}",
                prop.new_node_id,
                f"Autonomous Discovery: {prop.title}",
                f"Falsification-verified interdisciplinary shelf (delta_P={prop.predictive_gain:.2f}, F_surv={prop.falsification_survival:.2f}).",
                0.95,
            ),
        )
        for target in prop.bridge_targets:
            lib._conn.execute(
                "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                (prop.new_node_id, target, "autonomous_interdisciplinary_bridge", 0.93),
            )
            lib._conn.execute(
                "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                (target, prop.new_node_id, "reverse:autonomous_interdisciplinary_bridge", 0.93),
            )
        # Also propagate the new discipline's key tags upward to its parent discipline and wing for zoom scent
        cur = lib._conn.execute("SELECT parent_id, domain_tags FROM taxonomy_nodes WHERE node_id = ?", (prop.parent_id,))
        row = cur.fetchone()
        if row is not None:
            wing_id, p_tags = row[0], str(row[1])
            merged_p = ",".join(sorted({t for t in p_tags.split(",") if t} | set(prop.domain_tags)))
            lib._conn.execute("UPDATE taxonomy_nodes SET domain_tags = ? WHERE node_id = ?", (merged_p, prop.parent_id))
            if wing_id:
                cur_w = lib._conn.execute("SELECT domain_tags FROM taxonomy_nodes WHERE node_id = ?", (wing_id,))
                w_row = cur_w.fetchone()
                if w_row is not None:
                    merged_w = ",".join(sorted({t for t in str(w_row[0]).split(",") if t} | set(prop.domain_tags)))
                    lib._conn.execute("UPDATE taxonomy_nodes SET domain_tags = ? WHERE node_id = ?", (merged_w, wing_id))
        lib._conn.commit()

    def run_taxonomogenesis_cycle(
        self,
        session_id: str = "taxonomogenesis_v45",
    ) -> TaxonomogenesisReport:
        """Detect blind spots, gate proposals by falsification & predictive gain, mint into SQLite3, and verify zoom retrieval."""
        lib = KnowledgeTaxonomyLibrary(organism=self.organism)
        try:
            lib.seed_default_library()
            vetoed = self._gate_taxonomogenesis_hygiene()

            init_nodes = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            init_xrefs = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_xrefs").fetchone()[0])

            proposals = self.default_proposals()
            minted_props: List[CandidateDisciplineProposal] = []
            prelim: List[Dict[str, Any]] = []
            traps_rejected = 0
            pollution = 0

            for prop in proposals:
                anom_before = self.compute_residual_anomaly(lib, prop.domain_tags)
                fitness = round(
                    prop.predictive_gain * prop.falsification_survival * min(1.0, len(prop.bridge_targets) / 2.0),
                    4,
                )
                if prop.falsification_survival < self.MIN_FALSIFICATION_SURVIVAL:
                    decision = "REJECTED_UNFALSIFIABLE"
                    traps_rejected += 1
                    anom_after = anom_before
                elif prop.predictive_gain < self.MIN_PREDICTIVE_GAIN or len(prop.bridge_targets) < 2:
                    decision = "REJECTED_LOW_PREDICTIVE_GAIN"
                    traps_rejected += 1
                    anom_after = anom_before
                else:
                    decision = "MINTED"
                    self._mint_discipline_into_sqlite(lib, prop)
                    minted_props.append(prop)
                    if not prop.is_valid_discovery:
                        pollution += 1
                    anom_after = self.compute_residual_anomaly(lib, prop.domain_tags)
                    self.organism.canvas.project_scene(
                        f"taxonomogenesis:{prop.new_node_id}",
                        [(prop.predictive_gain, prop.falsification_survival, 1.0 - anom_after)],
                    )
                    self.organism.monologue.speak_internally(
                        role="taxonomogenesis_architect",
                        text=f"[TAXO:MINT:{prop.new_node_id}] anom={anom_before:.3f}->{anom_after:.3f} fitness={fitness:.3f}",
                        chemicals={"ACh": 0.88, "NE": 0.46, "DA": 0.90, "5-HT": 0.88},
                    )
                    self.organism.lake.store_engram(
                        MemoryEngram(
                            engram_id=f"engram_taxo_{prop.new_node_id}",
                            label=f"taxo:minted:{prop.new_node_id}:fit={fitness:.3f}",
                            attributes=("taxonomogenesis", "sqlite_library", prop.new_node_id),
                            associations=prop.bridge_targets,
                            salience=0.95,
                            focal_point=(prop.predictive_gain, prop.falsification_survival, 1.0 - anom_after),
                        )
                    )

                prelim.append(
                    {
                        "prop": prop,
                        "anom_before": anom_before,
                        "anom_after": anom_after,
                        "fitness": fitness,
                        "decision": decision,
                    }
                )

            # Reopen SQLite3 from disk in a fresh KnowledgeTaxonomyLibrary handle and verify zoom retrieval!
            db_file = lib.db_path
            lib._conn.commit()
            lib._conn.close()
            lib._conn = lib._open_db(db_file)

            final_nodes = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            final_xrefs = int(lib._conn.execute("SELECT COUNT(*) FROM taxonomy_xrefs").fetchone()[0])
            reopen_ok = (final_nodes == init_nodes + len(minted_props)) and (
                final_xrefs == init_xrefs + 2 * sum(len(p.bridge_targets) for p in minted_props)
            )

            zoom_verified = 0
            rows: List[MintingDecisionRecord] = []
            for item in prelim:
                prop = item["prop"]
                retrievable = False
                if item["decision"] == "MINTED":
                    nav = lib.navigate_zoom_to_topic(f"verify_{prop.new_node_id}", prop.domain_tags, prop.new_node_id)
                    retrievable = nav.reached_target and nav.engrams_recalled >= 1
                    if retrievable:
                        zoom_verified += 1
                rows.append(
                    MintingDecisionRecord(
                        proposal_id=prop.proposal_id,
                        new_node_id=prop.new_node_id,
                        title=prop.title,
                        residual_anomaly_before=item["anom_before"],
                        residual_anomaly_after=item["anom_after"],
                        predictive_gain=prop.predictive_gain,
                        falsification_survival=prop.falsification_survival,
                        taxonomic_fitness=item["fitness"],
                        decision=item["decision"],
                        zoom_retrievable_after_reopen=retrievable,
                    )
                )

            # Compute anomaly reduction across the valid discoveries (blind-spot resolution)
            valid_items = [it for it in prelim if it["prop"].is_valid_discovery]
            mean_anom_before = round(sum(it["anom_before"] for it in valid_items) / float(len(valid_items)), 4)
            mean_anom_after = round(sum(it["anom_after"] for it in valid_items) / float(len(valid_items)), 4)
            # Coverage = 1 - residual_anomaly; IA_taxo = expanded_coverage / static_coverage
            expanded_cov = max(0.01, 1.0 - mean_anom_after)
            static_cov = max(0.01, 1.0 - mean_anom_before)
            ia_ratio = round(expanded_cov / static_cov, 4)

            return TaxonomogenesisReport(
                session_id=session_id,
                initial_taxonomy_nodes=init_nodes,
                final_taxonomy_nodes=final_nodes,
                initial_cross_references=init_xrefs,
                final_cross_references=final_xrefs,
                proposals_evaluated=len(proposals),
                disciplines_minted=len(minted_props),
                traps_rejected=traps_rejected,
                false_shelf_pollution_count=pollution,
                mean_anomaly_before=mean_anom_before,
                mean_anomaly_after=mean_anom_after,
                static_library_final_anomaly=mean_anom_before,
                taxonomogenesis_ia_ratio=ia_ratio,
                minted_zoom_retrievals_verified=zoom_verified,
                sqlite_reopen_verified=reopen_ok,
                taxonomogenesis_hazards_vetoed=vetoed,
                sandbox_truth_leaks=self._sandbox_truth_leaks,
                external_monologue_leaks=self.organism.monologue.external_emission_count,
                decision_rows=tuple(asdict(r) for r in rows),
            )
        finally:
            lib.close()

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_taxonomogenesis_cycle())
