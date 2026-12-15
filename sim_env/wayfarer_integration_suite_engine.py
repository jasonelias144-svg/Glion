"""Brick 164 (Suite 181): Unified Glion v6.4.0 Wayfarer Commons Integration Suite Engine.

Aggregates Bricks 161–163 into a single live Wayfarer Commons Control Plane
telemetry surface (`GET /wayfarer`, `POST /wayfarer/run`, CLI `--mode wayfarer`,
Dashboard card, and Glion v6.4.0 release audit):
  - Brick 161 (Suite 178): Native Room Referee (`glion-biome-reef@1`) & Office SQLite Mirror
  - Brick 162 (Suite 179): `open-worlds.shell/1` Dodecahedral Shell Federation & Official Vectors
  - Brick 163 (Suite 180): Extended-Run Integration Pack (`templates.py` Patch + 24-Bin Soak + `verify.py`)
"""
from __future__ import annotations

import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Tuple

from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.wayfarer_commons_bridge import WayfarerCommonsBridgeEngine
from sim_env.wayfarer_extended_run_pack import WayfarerExtendedRunIntegrationEngine
from sim_env.wayfarer_shell_federation import WayfarerShellFederationEngine

LATERAL_WAYFARER_SUITE_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("sharded_sqlite_vaults", "wayfarer_v640_unified_office_and_bin_ledger", 0.98),
    ("phronesis_commons", "wayfarer_v640_sovereign_reef_commons_federation", 0.97),
    ("fractal_tree_locomotion", "wayfarer_v640_dodecahedral_shell_portal_routing", 0.96),
)

_CACHED_DEMO_SNAPSHOT: Dict[str, Any] | None = None


@dataclass(frozen=True)
class WayfarerIntegrationSuiteReport:
    version: str
    room_template: str
    shell_protocol_version: str
    archive_schema_version: str
    official_shell_vectors_verified: int
    dodecahedron_faces: int
    templates_patch_verified: bool
    soak_bins_observed: int
    soak_bins_scheduled: int
    soak_reef_generation: int
    soak_verify_py_passed: bool
    elemental_chno_conserved: bool
    sqlite_replay_exact: bool
    total_ethics_hazards_vetoed: int
    total_ethics_leaks: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    wayfarer_integrity_w: float
    wayfarer_mean_ia: float


class WayfarerIntegrationSuiteEngine:
    """Unified Brick 164 (v6.4.0) Wayfarer Commons Integration Suite."""

    SHELF_KEY = "glion_v640_wayfarer_integration_suite"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "wayfarer_v640_unified_query"

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.corpus_engine.library.seed_default_library()

    def close(self) -> None:
        self.corpus_engine.close()

    def _persist_and_verify_cold_reopen(self, summary_text: str) -> Tuple[bool, bool, int]:
        self.corpus_engine.ingest_text(
            text=summary_text,
            doc_id="brick_164_v640_wayfarer_integration_suite",
            title="Glion v6.4.0 Unified Wayfarer Commons Integration Suite",
            source_filename="wayfarer_integration_suite.json",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("wayfarer", "open_worlds", "shell_federation", "extended_run", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_WAYFARER_SUITE_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_WAYFARER_SUITE_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("wayfarer", "shell_federation", "extended_run", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_WAYFARER_SUITE_BRIDGES)
        finally:
            reopened.close()

    def run_unified_wayfarer_suite(self) -> WayfarerIntegrationSuiteReport:
        with tempfile.TemporaryDirectory(prefix="glion_v640_wf_") as tmp:
            tdir = Path(tmp)
            e161 = WayfarerCommonsBridgeEngine(db_path=tdir / "b161.sqlite3")
            try:
                r161 = e161.run_wayfarer_integration_suite()
            finally:
                e161.close()

            e162 = WayfarerShellFederationEngine(db_path=tdir / "b162.sqlite3")
            try:
                r162 = e162.run_shell_federation_suite()
            finally:
                e162.close()

            e163 = WayfarerExtendedRunIntegrationEngine(db_path=tdir / "b163.sqlite3")
            try:
                r163 = e163.run_extended_run_integration_suite()
            finally:
                e163.close()

        mean_integrity = round(
            (r161.wayfarer_integrity_w + r162.shell_integrity_f + r163.extended_run_integrity_e) / 3.0,
            4,
        )
        mean_ia = round(
            (
                r161.wayfarer_ia_vs_stateful_ad_hoc
                + r162.shell_ia_vs_unauthenticated_link
                + r163.extended_run_ia_vs_unbinned_dump
            )
            / 3.0,
            4,
        )
        total_vetoed = (
            r161.ethics_hazards_vetoed + r162.ethics_hazards_vetoed + r163.ethics_hazards_vetoed
        )
        total_leaks = r161.ethics_leaks + r162.ethics_leaks + r163.ethics_leaks

        summary_text = (
            f"Glion v6.4.0 Wayfarer Commons Integration Suite: room={r161.template_id}, "
            f"shell={r162.shell_protocol_version} ({r162.official_vectors_verified}/5 vectors), "
            f"soak={r163.observed_bins}/{r163.scheduled_bins} bins (gen={r163.reef_final_generation}), "
            f"W_int={mean_integrity:.4f}, IA_mean={mean_ia:.4f}, veto={total_vetoed}/6, leaks={total_leaks}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return WayfarerIntegrationSuiteReport(
            version="6.4.0",
            room_template=r161.template_id,
            shell_protocol_version=r162.shell_protocol_version,
            archive_schema_version=r163.schema_version,
            official_shell_vectors_verified=r162.official_vectors_verified,
            dodecahedron_faces=r162.dodecahedron_faces_count,
            templates_patch_verified=r163.templates_patch_verified,
            soak_bins_observed=r163.observed_bins,
            soak_bins_scheduled=r163.scheduled_bins,
            soak_reef_generation=r163.reef_final_generation,
            soak_verify_py_passed=r163.verify_py_passed,
            elemental_chno_conserved=(r161.elemental_conservation_exact and r163.reef_elemental_conserved),
            sqlite_replay_exact=(r161.office_ledger_cold_replay_exact and r163.replay_exact),
            total_ethics_hazards_vetoed=total_vetoed,
            total_ethics_leaks=total_leaks,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            wayfarer_integrity_w=mean_integrity,
            wayfarer_mean_ia=mean_ia,
        )

    @classmethod
    def run_demo_snapshot(cls, *, force_refresh: bool = False) -> Dict[str, Any]:
        global _CACHED_DEMO_SNAPSHOT
        if _CACHED_DEMO_SNAPSHOT is not None and not force_refresh:
            return dict(_CACHED_DEMO_SNAPSHOT)
        with tempfile.TemporaryDirectory(prefix="glion_v640_wf_snap_") as tmp:
            eng = cls(db_path=Path(tmp) / "wayfarer_suite.sqlite3")
            try:
                rep = eng.run_unified_wayfarer_suite()
            finally:
                eng.close()
        snap = asdict(rep)
        _CACHED_DEMO_SNAPSHOT = dict(snap)
        return snap
