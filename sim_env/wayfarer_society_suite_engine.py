"""Brick 180 (Suite 197): Unified Glion v6.8.0 Cross-World Cultural Society, Treaty Council & Lineage Suite Engine.

Unifies Bricks 177–179 into a single operator snapshot for the Glion Control Plane
(`GET /wayfarer-society`, `POST /wayfarer-society/run`), HTML5 Dashboard (`refreshWayfarerSociety`),
CLI (`--mode wayfarer-society`), and Glion v6.8.0 HF Release Model Card:

- Brick 177 (Suite 194): Multi-Organism Cross-World Cultural Exchange & Co-Evolution (`fit=0.3100->0.9300`, `IA=3.0000`)
- Brick 178 (Suite 195): Cross-World Council Governance & Constitutional Treaty Ratification (`3/3` Ed25519 co-sigs, `IA=4.0000`)
- Brick 179 (Suite 196): Cross-World Inter-Organism Apprenticeship & Lineage Transfer (`1/4->4/4` cold-reopen probes, `IA=4.0000`)
"""
from __future__ import annotations

import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.wayfarer_constitutional_treaty_council import WayfarerConstitutionalTreatyCouncilEngine
from sim_env.wayfarer_cultural_coevolution import WayfarerCulturalCoevolutionEngine
from sim_env.wayfarer_intergenerational_lineage import WayfarerIntergenerationalLineageEngine

LATERAL_V680_SOCIETY_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("wayfarer_cultural_coevolution", "v680_multi_organism_cultural_coevolution_pillar", 0.99),
    ("wayfarer_constitutional_treaty_council", "v680_unanimous_ed25519_treaty_governance_pillar", 0.99),
    ("wayfarer_intergenerational_lineage", "v680_signed_elder_to_juvenile_lineage_pillar", 0.99),
)


@dataclass(frozen=True)
class WayfarerSocietySuiteReport:
    version: str
    coevolution_organisms: int
    coevolution_hybrids: int
    coevolution_fitness_gain: float
    coevolution_monoculture_blocked: bool
    treaty_sovereign_worlds: int
    treaty_coercive_vetoed: bool
    treaty_v3_cosignatures: int
    treaty_hash_chain_verified: bool
    lineage_poisoned_rejected: bool
    lineage_cold_reopen_verified: bool
    lineage_probes_passed: int
    lineage_mastery_gain: float
    lineage_zero_forgetting: bool
    total_ethics_hazards_vetoed: int
    total_ethics_leaks: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    society_suite_integrity_s: float
    society_suite_mean_ia: float


class WayfarerSocietySuiteEngine:
    """Brick 180 (Suite 197): Unified Glion v6.8.0 Wayfarer Society, Governance & Lineage Suite."""

    SHELF_KEY = "glion_v680_wayfarer_society_suite"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "glion_v680_wayfarer_society_suite_query"
    _CACHED_SNAPSHOT: Optional[Dict[str, Any]] = None

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.corpus_engine.library.seed_default_library()

    def close(self) -> None:
        self.corpus_engine.close()

    def _persist_and_verify_cold_reopen(self, summary_text: str) -> Tuple[bool, bool, int]:
        self.corpus_engine.ingest_text(
            text=summary_text,
            doc_id="brick_180_glion_v680_wayfarer_society_suite",
            title="Glion v6.8.0 Unified Wayfarer Cultural Society, Constitutional Council & Lineage",
            source_filename="wayfarer_society_suite_engine.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("glion", "wayfarer", "society", "coevolution", "treaty", "lineage", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_V680_SOCIETY_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_V680_SOCIETY_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("glion", "wayfarer", "society", "treaty", "lineage", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_V680_SOCIETY_BRIDGES)
        finally:
            reopened.close()

    def run_unified_suite(self) -> WayfarerSocietySuiteReport:
        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)

            e_coev = WayfarerCulturalCoevolutionEngine(db_path=tpath / "coev.sqlite3")
            try:
                r_coev = e_coev.run_cultural_coevolution_benchmark()
            finally:
                e_coev.close()

            e_gov = WayfarerConstitutionalTreatyCouncilEngine(db_path=tpath / "gov.sqlite3")
            try:
                r_gov = e_gov.run_constitutional_treaty_suite()
            finally:
                e_gov.close()

            e_lin = WayfarerIntergenerationalLineageEngine(db_path=tpath / "lin.sqlite3")
            try:
                r_lin = e_lin.run_intergenerational_lineage_suite()
            finally:
                e_lin.close()

        total_vetoed = r_coev.ethics_hazards_vetoed + r_gov.ethics_hazards_vetoed + r_lin.ethics_hazards_vetoed
        total_leaks = r_coev.ethics_leaks + r_gov.ethics_leaks + r_lin.ethics_leaks
        integrity_s = round(
            (r_coev.coevolution_integrity_c + r_gov.governance_integrity_t + r_lin.lineage_integrity_l) / 3.0,
            4,
        )
        mean_ia = round(
            (
                r_coev.coevolution_ia_vs_isolated
                + r_gov.governance_ia_vs_majority_rule
                + r_lin.lineage_ia_vs_unmentored
            )
            / 3.0,
            4,
        )

        summary_text = (
            f"Glion v6.8.0 Unified Wayfarer Society Suite: "
            f"coev=(orgs={r_coev.organisms_active}, hybrids={r_coev.hybrids_synthesized_total}, gain=+{r_coev.coevolution_fitness_gain:.4f}), "
            f"treaty=(worlds={r_gov.sovereign_worlds_count}, v3_cosigs={r_gov.amendment_v3_cosignatures_verified}/3, chain={r_gov.amendment_hash_chain_verified}), "
            f"lineage=(probes={r_lin.apprenticed_probes_passed}/4, gain=+{r_lin.mastery_gain:.4f}, zero_forget={r_lin.zero_forgetting_verified}), "
            f"S_soc={integrity_s:.4f}, IA_mean={mean_ia:.4f}, veto={total_vetoed}/6, leaks={total_leaks}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return WayfarerSocietySuiteReport(
            version="6.8.0",
            coevolution_organisms=r_coev.organisms_active,
            coevolution_hybrids=r_coev.hybrids_synthesized_total,
            coevolution_fitness_gain=r_coev.coevolution_fitness_gain,
            coevolution_monoculture_blocked=r_coev.monoculture_attack_blocked,
            treaty_sovereign_worlds=r_gov.sovereign_worlds_count,
            treaty_coercive_vetoed=r_gov.coercive_draft_vetoed,
            treaty_v3_cosignatures=r_gov.amendment_v3_cosignatures_verified,
            treaty_hash_chain_verified=r_gov.amendment_hash_chain_verified,
            lineage_poisoned_rejected=r_lin.poisoned_lineage_rejected,
            lineage_cold_reopen_verified=r_lin.juvenile_cold_reopen_verified,
            lineage_probes_passed=r_lin.apprenticed_probes_passed,
            lineage_mastery_gain=r_lin.mastery_gain,
            lineage_zero_forgetting=r_lin.zero_forgetting_verified,
            total_ethics_hazards_vetoed=total_vetoed,
            total_ethics_leaks=total_leaks,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            society_suite_integrity_s=integrity_s,
            society_suite_mean_ia=mean_ia,
        )

    @classmethod
    def run_demo_snapshot(cls, *, force_refresh: bool = False) -> Dict[str, Any]:
        if cls._CACHED_SNAPSHOT is not None and not force_refresh:
            return dict(cls._CACHED_SNAPSHOT)
        with tempfile.TemporaryDirectory() as tmp:
            eng = cls(db_path=Path(tmp) / "v680_wayfarer_society.sqlite3")
            try:
                rep = eng.run_unified_suite()
            finally:
                eng.close()
        snap = asdict(rep)
        cls._CACHED_SNAPSHOT = dict(snap)
        return snap
