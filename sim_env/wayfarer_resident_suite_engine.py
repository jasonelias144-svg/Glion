"""Brick 168 (Suite 185): Unified Glion v6.5.0 Wayfarer Resident & Cross-World Visits Suite Engine.

Aggregates Bricks 165–167 into a unified live Control Plane telemetry surface
(`GET /wayfarer-resident`, `POST /wayfarer-resident/run`, CLI `--mode wayfarer-resident`,
Dashboard card, and Glion v6.5.0 release audit):
  - Brick 165 (Suite 182): Live Wayfarer Resident Agent (`hermes_turn`, 5 rooms, noticeboard, council)
  - Brick 166 (Suite 183): Live Wayfarer HTTP Cabin Client & Resident Daemon (`GET /state`, `POST /commands`, `409` retry, `403` guards)
  - Brick 167 (Suite 184): Cross-World `world_visits` Portal Bridge (`foley-house` + `glion-reef-visit`, exact `replay.py`, 15-min lease sweep)
"""
from __future__ import annotations

import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Tuple

from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.wayfarer_http_resident_daemon import WayfarerHttpResidentDaemonEngine
from sim_env.wayfarer_resident_agent import WayfarerResidentAgentEngine
from sim_env.wayfarer_world_visits_bridge import WayfarerWorldVisitsBridgeEngine

LATERAL_RESIDENT_SUITE_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("phronesis_commons", "wayfarer_v650_resident_and_council_civic_stewardship", 0.98),
    ("sharded_sqlite_vaults", "wayfarer_v650_http_daemon_and_world_visits_replay", 0.97),
    ("fractal_tree_locomotion", "wayfarer_v650_bidirectional_cross_world_portal", 0.96),
)

_CACHED_DEMO_SNAPSHOT: Dict[str, Any] | None = None


@dataclass(frozen=True)
class WayfarerResidentSuiteReport:
    version: str
    actor_id: str
    rooms_participated: int
    hermes_wire_verified: bool
    noticeboard_encounters_verified: bool
    council_unanimous_serving: bool
    http_radio_answered: int
    http_conflicts_409_recovered: int
    http_auth_and_role_403_verified: bool
    foley_cut_sealed: bool
    glion_reef_visit_generation: int
    glion_reef_visit_chno_conserved: bool
    world_visits_lease_expiry_verified: bool
    total_ethics_hazards_vetoed: int
    total_ethics_leaks: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    resident_suite_integrity_r: float
    resident_suite_mean_ia: float


class WayfarerResidentSuiteEngine:
    """Unified Brick 168 (v6.5.0) Wayfarer Resident & Cross-World Visits Suite."""

    SHELF_KEY = "glion_v650_wayfarer_resident_suite"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "wayfarer_v650_resident_suite_query"

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.corpus_engine.library.seed_default_library()

    def close(self) -> None:
        self.corpus_engine.close()

    def _persist_and_verify_cold_reopen(self, summary_text: str) -> Tuple[bool, bool, int]:
        self.corpus_engine.ingest_text(
            text=summary_text,
            doc_id="brick_168_v650_wayfarer_resident_suite",
            title="Glion v6.5.0 Unified Wayfarer Resident & Cross-World Visits Suite",
            source_filename="wayfarer_resident_suite.json",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("wayfarer", "resident_agent", "http_daemon", "world_visits", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_RESIDENT_SUITE_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_RESIDENT_SUITE_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("wayfarer", "resident_agent", "world_visits", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_RESIDENT_SUITE_BRIDGES)
        finally:
            reopened.close()

    def run_unified_resident_suite(self) -> WayfarerResidentSuiteReport:
        with tempfile.TemporaryDirectory(prefix="glion_v650_wfr_") as tmp:
            tdir = Path(tmp)
            e165 = WayfarerResidentAgentEngine(db_path=tdir / "b165.sqlite3")
            try:
                r165 = e165.run_resident_agent_suite()
            finally:
                e165.close()

            e166 = WayfarerHttpResidentDaemonEngine(db_path=tdir / "b166.sqlite3")
            try:
                r166 = e166.run_http_daemon_suite()
            finally:
                e166.close()

            e167 = WayfarerWorldVisitsBridgeEngine(db_path=tdir / "b167.sqlite3")
            try:
                r167 = e167.run_world_visits_suite()
            finally:
                e167.close()

        mean_integrity = round(
            (r165.resident_integrity_r + r166.daemon_integrity_d + r167.portal_integrity_p) / 3.0,
            4,
        )
        mean_ia = round(
            (
                r165.resident_ia_vs_stateless_bot
                + r166.daemon_ia_vs_blind_poller
                + r167.portal_ia_vs_untracked_visit
            )
            / 3.0,
            4,
        )
        total_vetoed = (
            r165.ethics_hazards_vetoed + r166.ethics_hazards_vetoed + r167.ethics_hazards_vetoed
        )
        total_leaks = r165.ethics_leaks + r166.ethics_leaks + r167.ethics_leaks

        summary_text = (
            f"Glion v6.5.0 Wayfarer Resident & Cross-World Visits Suite ({r165.actor_id}): "
            f"rooms={r165.rooms_participated}/5, radio={r166.radio_questions_answered}/2, "
            f"409_recovered={r166.conflicts_409_recovered}, foley_sealed={r167.foley_cut_sealed}, "
            f"reef_visit_gen={r167.glion_reef_generation}, R_wf={mean_integrity:.4f}, "
            f"IA_mean={mean_ia:.4f}, veto={total_vetoed}/6, leaks={total_leaks}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return WayfarerResidentSuiteReport(
            version="6.5.0",
            actor_id=r165.actor_id,
            rooms_participated=r165.rooms_participated,
            hermes_wire_verified=(r165.hermes_invite_line_valid and r165.hermes_normal_reply_valid),
            noticeboard_encounters_verified=r165.encounters_audit_passed,
            council_unanimous_serving=r165.council_unanimous_serving,
            http_radio_answered=r166.radio_questions_answered,
            http_conflicts_409_recovered=r166.conflicts_409_recovered,
            http_auth_and_role_403_verified=(
                r166.auth_403_bad_token_rejected and r166.role_403_privileged_op_rejected
            ),
            foley_cut_sealed=r167.foley_cut_sealed,
            glion_reef_visit_generation=r167.glion_reef_generation,
            glion_reef_visit_chno_conserved=r167.glion_reef_chno_conserved,
            world_visits_lease_expiry_verified=r167.idle_lease_expiry_verified,
            total_ethics_hazards_vetoed=total_vetoed,
            total_ethics_leaks=total_leaks,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            resident_suite_integrity_r=mean_integrity,
            resident_suite_mean_ia=mean_ia,
        )

    @classmethod
    def run_demo_snapshot(cls, *, force_refresh: bool = False) -> Dict[str, Any]:
        global _CACHED_DEMO_SNAPSHOT
        if _CACHED_DEMO_SNAPSHOT is not None and not force_refresh:
            return dict(_CACHED_DEMO_SNAPSHOT)
        with tempfile.TemporaryDirectory(prefix="glion_v650_wfr_snap_") as tmp:
            eng = cls(db_path=Path(tmp) / "wayfarer_resident_suite.sqlite3")
            try:
                rep = eng.run_unified_resident_suite()
            finally:
                eng.close()
        snap = asdict(rep)
        _CACHED_DEMO_SNAPSHOT = dict(snap)
        return snap
