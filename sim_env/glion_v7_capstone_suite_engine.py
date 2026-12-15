"""Brick 183 (Suite 200): Unified Glion v7.0.0 Multiverse Capstone Suite Engine.

Unifies the Glion v7.0.0 Capstone pillars into a single operator snapshot for the
Control Plane (`GET /v7-capstone`, `POST /v7-capstone/run`), HTML5 Dashboard
(`refreshV7Capstone`), CLI (`--mode v7-capstone`), and Glion v7.0.0 HF Model Card:

- Brick 181 (Suite 198): Full-Stack Live Wayfarer Multiverse Civilization Epoch (`7` concurrent surfaces,
  `4/4` Ed25519 treaty co-sigs, `422` tamper block, `/healthz` `200->503->200`, `2h` backup failover ->
  `rev=3` `3h` heal, online SQLite snapshot, `G0 -> G1` `4/4` zero-forgetting lineage, `E_civ=1.0000`, `IA=5.0000`)
- Brick 182 (Suite 199): Cross-Protocol Open-Worlds Conformance Matrix (`5/5` protocols: `WCP/0.4` RFC 8032,
  `open-worlds.shell/1` `5/5` official vectors, `admin_cabin` `403/200/409`, `world_visits` SQLite replay + `CHNO`,
  `wayfarer-commons-observed-edition/v1` `verify.py`, Ed25519 conformance certificate, `K_conf=1.0000`, `IA=5.0000`)
"""
from __future__ import annotations

import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.open_worlds_conformance_matrix import OpenWorldsConformanceMatrixEngine
from sim_env.wayfarer_civilization_epoch import WayfarerCivilizationEpochEngine

LATERAL_V700_CAPSTONE_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("wayfarer_civilization_epoch", "v700_capstone_full_stack_7_surface_live_epoch_pillar", 0.99),
    ("open_worlds_conformance_matrix", "v700_capstone_5_protocol_signed_conformance_pillar", 0.99),
    ("glion_v680_wayfarer_society_suite", "v700_capstone_multiverse_society_and_lineage_continuity", 0.99),
)


@dataclass(frozen=True)
class GlionV7CapstoneSuiteReport:
    version: str
    epoch_live_surfaces: int
    epoch_treaty_cosignatures: int
    epoch_healthz_outage_503: bool
    epoch_healthz_recovered_200: bool
    epoch_healed_rev3_3h: bool
    epoch_juvenile_g1_probes: int
    epoch_juvenile_zero_forgetting: bool
    conformance_protocols_verified: int
    conformance_rfc8032_vectors: int
    conformance_shell1_vectors: int
    conformance_cert_ed25519_verified: bool
    conformance_cert_sha256_short: str
    total_ethics_hazards_vetoed: int
    total_ethics_leaks: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    v7_capstone_integrity: float
    v7_capstone_mean_ia: float


class GlionV7CapstoneSuiteEngine:
    """Brick 183 (Suite 200): Unified Glion v7.0.0 Multiverse Capstone Suite."""

    SHELF_KEY = "glion_v700_multiverse_capstone"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "glion_v700_multiverse_capstone_query"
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
            doc_id="brick_183_glion_v700_multiverse_capstone",
            title="Glion v7.0.0 Multiverse Capstone: Live Civilization Epoch & 5-Protocol Conformance",
            source_filename="glion_v7_capstone_suite_engine.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("glion", "v7", "capstone", "multiverse", "conformance", "civilization", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_V700_CAPSTONE_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_V700_CAPSTONE_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("glion", "v7", "capstone", "multiverse", "conformance", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_V700_CAPSTONE_BRIDGES)
        finally:
            reopened.close()

    def run_capstone_suite(self) -> GlionV7CapstoneSuiteReport:
        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)

            e_civ = WayfarerCivilizationEpochEngine(db_path=tpath / "civ.sqlite3")
            try:
                r_civ = e_civ.run_civilization_epoch()
            finally:
                e_civ.close()

            e_conf = OpenWorldsConformanceMatrixEngine(db_path=tpath / "conf.sqlite3")
            try:
                r_conf = e_conf.run_conformance_matrix()
            finally:
                e_conf.close()

        total_vetoed = r_civ.ethics_hazards_vetoed + r_conf.ethics_hazards_vetoed
        total_leaks = r_civ.ethics_leaks + r_conf.ethics_leaks
        integrity_v7 = round(
            (r_civ.civilization_epoch_integrity_e + r_conf.conformance_integrity_k) / 2.0,
            4,
        )
        mean_ia = round(
            (r_civ.civilization_epoch_ia + r_conf.conformance_ia_vs_single_layer) / 2.0,
            4,
        )

        summary_text = (
            f"Glion v7.0.0 Multiverse Capstone (Suite 200): "
            f"epoch=(surfaces={r_civ.live_surfaces_concurrent}, treaty={r_civ.treaty_cosignatures_verified}/4, "
            f"503->200={r_civ.hard_partition_healthz_503}/{r_civ.healthz_recovered_200}, rev3={r_civ.partition_healed_rev3_3h}, "
            f"juv={r_civ.juvenile_g1_probes_passed}/4), "
            f"conformance=(protocols={r_conf.protocols_verified_count}/5, rfc8032={r_conf.wcp04_rfc8032_vectors_passed}/2, "
            f"shell1={r_conf.shell1_official_vectors_passed}/5, cert={r_conf.certificate_ed25519_verified}, sha={r_conf.certificate_sha256_short}), "
            f"V7_cap={integrity_v7:.4f}, IA_mean={mean_ia:.4f}, veto={total_vetoed}/4, leaks={total_leaks}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return GlionV7CapstoneSuiteReport(
            version="7.0.0",
            epoch_live_surfaces=r_civ.live_surfaces_concurrent,
            epoch_treaty_cosignatures=r_civ.treaty_cosignatures_verified,
            epoch_healthz_outage_503=r_civ.hard_partition_healthz_503,
            epoch_healthz_recovered_200=r_civ.healthz_recovered_200,
            epoch_healed_rev3_3h=r_civ.partition_healed_rev3_3h,
            epoch_juvenile_g1_probes=r_civ.juvenile_g1_probes_passed,
            epoch_juvenile_zero_forgetting=r_civ.juvenile_zero_forgetting,
            conformance_protocols_verified=r_conf.protocols_verified_count,
            conformance_rfc8032_vectors=r_conf.wcp04_rfc8032_vectors_passed,
            conformance_shell1_vectors=r_conf.shell1_official_vectors_passed,
            conformance_cert_ed25519_verified=r_conf.certificate_ed25519_verified,
            conformance_cert_sha256_short=r_conf.certificate_sha256_short,
            total_ethics_hazards_vetoed=total_vetoed,
            total_ethics_leaks=total_leaks,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            v7_capstone_integrity=integrity_v7,
            v7_capstone_mean_ia=mean_ia,
        )

    @classmethod
    def run_demo_snapshot(cls, *, force_refresh: bool = False) -> Dict[str, Any]:
        if cls._CACHED_SNAPSHOT is not None and not force_refresh:
            return dict(cls._CACHED_SNAPSHOT)
        with tempfile.TemporaryDirectory() as tmp:
            eng = cls(db_path=Path(tmp) / "v700_capstone.sqlite3")
            try:
                rep = eng.run_capstone_suite()
            finally:
                eng.close()
        snap = asdict(rep)
        cls._CACHED_SNAPSHOT = dict(snap)
        return snap
