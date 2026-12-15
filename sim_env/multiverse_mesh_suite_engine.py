"""Brick 172 (Suite 189): Unified Glion v6.6.0 Multiverse Mesh, Rehearsal & Longitudinal Suite Engine.

Aggregates Bricks 169–171 into a unified live Control Plane telemetry surface
(`GET /multiverse-mesh`, `POST /multiverse-mesh/run`, CLI `--mode multiverse-mesh`,
Dashboard card, and Glion v6.6.0 release audit):
  - Brick 169 (Suite 186): Multi-World Live Federated Rehearsal (4 live surfaces, 3 residents, `verify.py`)
  - Brick 170 (Suite 187): Multi-Edition Longitudinal Circadian Learning (`E1=1 -> E2=5 -> E3=5`, `4/4` retention)
  - Brick 171 (Suite 188): 4-World Federated Mesh (`4/4` HTTP nodes, 3-hop primary + `409` 2-hop failover)
"""
from __future__ import annotations

import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Tuple

from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.wayfarer_federated_rehearsal import WayfarerFederatedRehearsalEngine
from sim_env.wayfarer_four_world_mesh import WayfarerFourWorldMeshEngine
from sim_env.wayfarer_longitudinal_editions import WayfarerLongitudinalEditionsEngine

LATERAL_MULTIVERSE_MESH_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("fractal_tree_locomotion", "multiverse_v660_four_world_failover_mesh_routing", 0.99),
    ("sharded_sqlite_vaults", "multiverse_v660_longitudinal_circadian_editions_vault", 0.98),
    ("phronesis_commons", "multiverse_v660_live_federated_rehearsal_stewardship", 0.97),
)

_CACHED_DEMO_SNAPSHOT: Dict[str, Any] | None = None


@dataclass(frozen=True)
class MultiverseMeshSuiteReport:
    version: str
    rehearsal_edition: str
    rehearsal_concurrent_residents: int
    rehearsal_verify_py_passed: bool
    longitudinal_editions_completed: int
    longitudinal_generation_gain: int
    longitudinal_zero_forgetting: bool
    mesh_nodes_online: int
    mesh_primary_hops: int
    mesh_revoked_409_failover_hops: int
    total_ethics_hazards_vetoed: int
    total_ethics_leaks: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    multiverse_mesh_integrity_u: float
    multiverse_mesh_mean_ia: float


class MultiverseMeshSuiteEngine:
    """Unified Brick 172 (v6.6.0) Multiverse Mesh, Rehearsal & Longitudinal Suite."""

    SHELF_KEY = "glion_v660_multiverse_mesh_suite"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "multiverse_v660_mesh_suite_query"

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.corpus_engine.library.seed_default_library()

    def close(self) -> None:
        self.corpus_engine.close()

    def _persist_and_verify_cold_reopen(self, summary_text: str) -> Tuple[bool, bool, int]:
        self.corpus_engine.ingest_text(
            text=summary_text,
            doc_id="brick_172_v660_multiverse_mesh_suite",
            title="Glion v6.6.0 Unified Multiverse Mesh, Rehearsal & Longitudinal Editions Suite",
            source_filename="multiverse_mesh_suite.json",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("multiverse", "wayfarer", "federated_mesh", "longitudinal", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_MULTIVERSE_MESH_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_MULTIVERSE_MESH_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("multiverse", "federated_mesh", "longitudinal", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_MULTIVERSE_MESH_BRIDGES)
        finally:
            reopened.close()

    def run_unified_multiverse_mesh_suite(self) -> MultiverseMeshSuiteReport:
        with tempfile.TemporaryDirectory(prefix="glion_v660_mm_") as tmp:
            tdir = Path(tmp)
            e169 = WayfarerFederatedRehearsalEngine(db_path=tdir / "b169.sqlite3")
            try:
                r169 = e169.run_federated_rehearsal()
            finally:
                e169.close()

            e170 = WayfarerLongitudinalEditionsEngine(db_path=tdir / "b170.sqlite3")
            try:
                r170 = e170.run_longitudinal_editions_suite()
            finally:
                e170.close()

            e171 = WayfarerFourWorldMeshEngine(db_path=tdir / "b171.sqlite3")
            try:
                r171 = e171.run_four_world_mesh_suite()
            finally:
                e171.close()

        mean_integrity = round(
            (r169.rehearsal_integrity_h + r170.longitudinal_integrity_l + r171.mesh_integrity_m) / 3.0,
            4,
        )
        mean_ia = round(
            (
                r169.rehearsal_ia_vs_isolated_mocks
                + r170.longitudinal_ia_vs_amnesic_resident
                + r171.mesh_ia_vs_static_hub
            )
            / 3.0,
            4,
        )
        total_vetoed = (
            r169.ethics_hazards_vetoed + r170.ethics_hazards_vetoed + r171.ethics_hazards_vetoed
        )
        total_leaks = r169.ethics_leaks + r170.ethics_leaks + r171.ethics_leaks

        summary_text = (
            f"Glion v6.6.0 Multiverse Mesh Suite: rehearsal={r169.edition} (verify_py={r169.rehearsal_verify_py_passed}), "
            f"longitudinal=(editions={r170.editions_completed}, gain=+{r170.cross_edition_generation_gain}, zero_forgetting={r170.zero_catastrophic_forgetting}), "
            f"mesh=(nodes={r171.nodes_online}/4, primary={r171.primary_multi_hop_count}h, failover={r171.failover_rerouted_hops}h), "
            f"U_mesh={mean_integrity:.4f}, IA_mean={mean_ia:.4f}, veto={total_vetoed}/6, leaks={total_leaks}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return MultiverseMeshSuiteReport(
            version="6.6.0",
            rehearsal_edition=r169.edition,
            rehearsal_concurrent_residents=r169.concurrent_residents,
            rehearsal_verify_py_passed=r169.rehearsal_verify_py_passed,
            longitudinal_editions_completed=r170.editions_completed,
            longitudinal_generation_gain=r170.cross_edition_generation_gain,
            longitudinal_zero_forgetting=r170.zero_catastrophic_forgetting,
            mesh_nodes_online=r171.nodes_online,
            mesh_primary_hops=r171.primary_multi_hop_count,
            mesh_revoked_409_failover_hops=r171.failover_rerouted_hops,
            total_ethics_hazards_vetoed=total_vetoed,
            total_ethics_leaks=total_leaks,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            multiverse_mesh_integrity_u=mean_integrity,
            multiverse_mesh_mean_ia=mean_ia,
        )

    @classmethod
    def run_demo_snapshot(cls, *, force_refresh: bool = False) -> Dict[str, Any]:
        global _CACHED_DEMO_SNAPSHOT
        if _CACHED_DEMO_SNAPSHOT is not None and not force_refresh:
            return dict(_CACHED_DEMO_SNAPSHOT)
        with tempfile.TemporaryDirectory(prefix="glion_v660_mm_snap_") as tmp:
            eng = cls(db_path=Path(tmp) / "multiverse_mesh_suite.sqlite3")
            try:
                rep = eng.run_unified_multiverse_mesh_suite()
            finally:
                eng.close()
        snap = asdict(rep)
        _CACHED_DEMO_SNAPSHOT = dict(snap)
        return snap
