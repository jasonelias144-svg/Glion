"""Brick 176 (Suite 193): Unified Glion v6.7.0 Wayfarer Resilience, Deployment Ops & Disaster Recovery Suite Engine.

Unifies Bricks 173–175 into a single operator snapshot for the Glion Control Plane
(`GET /wayfarer-ops`, `POST /wayfarer-ops/run`), HTML5 Dashboard (`refreshWayfarerOps`),
CLI (`--mode wayfarer-ops`), and Glion v6.7.0 HF Release Model Card:

- Brick 173 (Suite 190): Adversarial Network Partition & Byzantine Seam-Recovery (`5/5` faults)
- Brick 174 (Suite 191): Live Wayfarer Deployment & Ops Bundle (`systemd`, Docker Compose, `/healthz`, `/metrics`)
- Brick 175 (Suite 192): Live Disaster Recovery, Snapshot Rollback & Ed25519 Key-Rotation Drill (`gen1 -> gen2`)
"""
from __future__ import annotations

import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.wayfarer_byzantine_mesh_recovery import WayfarerByzantineMeshRecoveryEngine
from sim_env.wayfarer_deployment_ops_bundle import WayfarerDeploymentOpsBundleEngine
from sim_env.wayfarer_disaster_recovery_drill import WayfarerDisasterRecoveryDrillEngine

LATERAL_V670_OPS_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("wayfarer_byzantine_mesh_recovery", "v670_byzantine_partition_and_seam_recovery_pillar", 0.99),
    ("wayfarer_deployment_ops_bundle", "v670_turnkey_systemd_docker_healthz_ops_pillar", 0.99),
    ("wayfarer_disaster_recovery_drill", "v670_sqlite_snapshot_rollback_and_key_rotation_pillar", 0.99),
)


@dataclass(frozen=True)
class WayfarerOpsResilienceSuiteReport:
    version: str
    byzantine_faults_survived: int
    byzantine_partition_failover_hops: int
    byzantine_healed_primary_hops: int
    ops_artifacts_generated: int
    ops_healthz_503_on_outage: bool
    ops_healthz_200_recovered: bool
    ops_metrics_prometheus_verified: bool
    dr_pre_disaster_revision: int
    dr_pre_disaster_generation: int
    dr_replay_sha256_bit_identical: bool
    dr_gen1_retired_409: bool
    dr_gen2_seam_rebound_302: bool
    total_ethics_hazards_vetoed: int
    total_ethics_leaks: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ops_resilience_integrity_p: float
    ops_resilience_mean_ia: float


class WayfarerOpsResilienceSuiteEngine:
    """Brick 176 (Suite 193): Unified Glion v6.7.0 Wayfarer Resilience & Ops Suite."""

    SHELF_KEY = "glion_v670_wayfarer_ops_resilience"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "glion_v670_wayfarer_ops_resilience_query"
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
            doc_id="brick_176_glion_v670_wayfarer_ops_resilience",
            title="Glion v6.7.0 Unified Wayfarer Resilience, Deployment Ops & Disaster Recovery",
            source_filename="wayfarer_ops_resilience_suite_engine.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("glion", "wayfarer", "byzantine", "ops", "disaster_recovery", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_V670_OPS_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_V670_OPS_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("glion", "wayfarer", "ops", "disaster_recovery", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_V670_OPS_BRIDGES)
        finally:
            reopened.close()

    def run_unified_suite(self) -> WayfarerOpsResilienceSuiteReport:
        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)

            e_byz = WayfarerByzantineMeshRecoveryEngine(db_path=tpath / "byz.sqlite3")
            try:
                r_byz = e_byz.run_byzantine_recovery_benchmark()
            finally:
                e_byz.close()

            e_ops = WayfarerDeploymentOpsBundleEngine(db_path=tpath / "ops.sqlite3")
            try:
                r_ops = e_ops.run_deployment_ops_suite()
            finally:
                e_ops.close()

            e_dr = WayfarerDisasterRecoveryDrillEngine(db_path=tpath / "dr.sqlite3")
            try:
                r_dr = e_dr.run_disaster_recovery_drill()
            finally:
                e_dr.close()

        total_vetoed = r_byz.ethics_hazards_vetoed + r_ops.ethics_hazards_vetoed + r_dr.ethics_hazards_vetoed
        total_leaks = r_byz.ethics_leaks + r_ops.ethics_leaks + r_dr.ethics_leaks
        integrity_p = round(
            (r_byz.byzantine_recovery_b + r_ops.ops_bundle_integrity_o + r_dr.dr_integrity_d) / 3.0,
            4,
        )
        mean_ia = round(
            (
                r_byz.byzantine_ia_vs_naive_hub
                + r_ops.ops_ia_vs_unmonitored_launch
                + r_dr.dr_ia_vs_unverified_recovery
            )
            / 3.0,
            4,
        )

        summary_text = (
            f"Glion v6.7.0 Unified Wayfarer Ops & Resilience Suite: "
            f"byzantine_faults={r_byz.byzantine_faults_survived}/5 ({r_byz.partition_failover_hops}h->{r_byz.healed_primary_hops}h), "
            f"ops_artifacts={r_ops.artifacts_generated} (503={r_ops.healthz_503_on_shell_outage}, rec={r_ops.healthz_200_after_recovery}), "
            f"dr_restore_exact={r_dr.replay_sha256_bit_identical} (gen1_409={r_dr.gen1_retired_returned_409}, gen2_302={r_dr.gen2_seam_rebound_302}), "
            f"P_ops={integrity_p:.4f}, IA_mean={mean_ia:.4f}, veto={total_vetoed}/6, leaks={total_leaks}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return WayfarerOpsResilienceSuiteReport(
            version="6.7.0",
            byzantine_faults_survived=r_byz.byzantine_faults_survived,
            byzantine_partition_failover_hops=r_byz.partition_failover_hops,
            byzantine_healed_primary_hops=r_byz.healed_primary_hops,
            ops_artifacts_generated=r_ops.artifacts_generated,
            ops_healthz_503_on_outage=r_ops.healthz_503_on_shell_outage,
            ops_healthz_200_recovered=r_ops.healthz_200_after_recovery,
            ops_metrics_prometheus_verified=r_ops.metrics_prometheus_verified,
            dr_pre_disaster_revision=r_dr.pre_disaster_revision,
            dr_pre_disaster_generation=r_dr.pre_disaster_generation,
            dr_replay_sha256_bit_identical=r_dr.replay_sha256_bit_identical,
            dr_gen1_retired_409=r_dr.gen1_retired_returned_409,
            dr_gen2_seam_rebound_302=r_dr.gen2_seam_rebound_302,
            total_ethics_hazards_vetoed=total_vetoed,
            total_ethics_leaks=total_leaks,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            ops_resilience_integrity_p=integrity_p,
            ops_resilience_mean_ia=mean_ia,
        )

    @classmethod
    def run_demo_snapshot(cls, *, force_refresh: bool = False) -> Dict[str, Any]:
        if cls._CACHED_SNAPSHOT is not None and not force_refresh:
            return dict(cls._CACHED_SNAPSHOT)
        with tempfile.TemporaryDirectory() as tmp:
            eng = cls(db_path=Path(tmp) / "v670_wayfarer_ops.sqlite3")
            try:
                rep = eng.run_unified_suite()
            finally:
                eng.close()
        snap = asdict(rep)
        cls._CACHED_SNAPSHOT = dict(snap)
        return snap
