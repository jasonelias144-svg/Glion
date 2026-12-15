"""Brick 187 & Brick 192 (Suites 204 & 209): Unified Glion v7.2.0 Base-Networks Suite Engine.

Unifies all 7 Glion Base-Network pillars (TriNet + Circadian Wake-Sleep + Involute Unit 0 +
MycoNet Core + Anastomosis Commons + Spatial Swarm & Wound Healing + Sequential Learning)
into a single operator snapshot for the Control Plane (`GET /base-networks`, `POST /base-networks/run`),
HTML5 Dashboard (`refreshBaseNetworks`), CLI (`--mode base-networks`, `--mode myconet`),
and Glion v7.2.0 HF Model Card:

- Brick 184 (Suite 201): Glion-TriNet Hybrids (`H_trinet=1.0000`)
- Brick 185 (Suite 202): Glion-TriNet Circadian Wake-Sleep (`S_sleep=1.0000`)
- Brick 186 (Suite 203): Glion-Involute & TriNet+Involute Hybrids (`I_inv=1.0000`)
- Brick 188 (Suite 205): Glion-MycoNet Core & TriModal (`TriNet+Involute+MycoNet`, `M_myco=1.0000`)
- Brick 189 (Suite 206): Multi-Organism Anastomosis & Circadian Spore Commons (`A_myco=1.0000`)
- Brick 190 (Suite 207): 2D Spatial Swarm, Spitzenkörper Blend & Wound Healing (`W_heal=1.0000`)
- Brick 191 (Suite 208): Network-Scale Sequential Learning & Colony Memory (`L_seq=1.0000`)
"""
from __future__ import annotations

import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_involute_hybrid_engine import GlionInvoluteHybridEngine
from sim_env.glion_myconet_anastomosis_engine import GlionMycoNetAnastomosisEngine
from sim_env.glion_myconet_hybrid_engine import GlionMycoNetHybridEngine
from sim_env.glion_myconet_sequential_learning_engine import GlionMycoNetSequentialLearningEngine
from sim_env.glion_myconet_wound_healing_engine import GlionMycoNetWoundHealingEngine
from sim_env.glion_trinet_hybrid_engine import GlionTriNetHybridEngine
from sim_env.glion_trinet_sleep_consolidation import GlionTriNetSleepConsolidationEngine

LATERAL_V720_BASE_NETWORK_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("glion_trinet_hybrids", "v720_trinet_single_bicameral_triensemble_pillar", 0.99),
    ("glion_trinet_sleep_consolidation", "v720_trinet_circadian_ffast_to_wbase_pillar", 0.99),
    ("glion_involute_hybrids", "v720_involute_unit0_and_heterogeneous_trinet_involute_pillar", 0.99),
    ("glion_myconet_hybrids", "v720_myconet_core_and_trimodal_consensus_pillar", 0.99),
    ("glion_myconet_anastomosis", "v720_myconet_anastomosis_and_circadian_spores_pillar", 0.99),
    ("glion_myconet_wound_healing", "v720_myconet_spatial_swarm_and_wound_healing_pillar", 0.99),
    ("glion_myconet_sequential_learning", "v720_myconet_sequential_learning_pillar", 0.99),
)


@dataclass(frozen=True)
class GlionBaseNetworkSuiteReport:
    version: str
    # v7.1.0 pillars (backward compatible)
    trinet_adapters_verified: int
    trinet_cache_o1_bytes: int
    trinet_hybrid_ia: float
    sleep_3day_retention: float
    sleep_consolidation_ia: float
    sleep_zero_forgetting: bool
    sleep_poison_blocked: int
    involute_cache_o1_bytes: int
    involute_gf2_involution_verified: bool
    involute_hybrid_ia: float
    heterogeneous_consensus_verified: bool
    reef_chno_conserved_all: bool
    total_ethics_hazards_vetoed: int
    total_ethics_leaks: int
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    v710_base_network_integrity: float
    v710_base_network_mean_ia: float
    # v7.2.0 MycoNet & Tri-Modal pillars
    myconet_core_integrity: float
    myconet_o1_state_bytes: int
    myconet_trimodal_consensus: bool
    anastomosis_integrity: float
    anastomosis_mass_err: float
    anastomosis_vcg_blocked: int
    wound_healing_integrity: float
    wound_blend_ratio: float
    wound_repop_ratio: float
    sequential_learning_integrity: float
    seq_persistent_uplift: float
    seq_spore_uplift: float
    seq_lesion_uplift: float
    seq_reversal_shifted: bool
    v720_myconet_integrity: float
    v720_unified_base_network_integrity: float
    v720_unified_mean_ia: float
    v720_total_ethics_hazards_vetoed: int
    v720_total_ethics_leaks: int


class GlionBaseNetworkSuiteEngine:
    """Bricks 187 & 192 (Suites 204 & 209): Unified Glion v7.2.0 Base-Networks Suite."""

    SHELF_KEY = "glion_v720_base_networks"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "glion_v720_base_networks_query"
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
            doc_id="brick_192_glion_v720_base_networks",
            title="Glion v7.2.0 Unified Base-Networks: TriNet, Involute Unit 0 & MycoNet Suite",
            source_filename="glion_base_network_suite_engine.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("glion", "v720", "trinet", "involute", "myconet", "base_networks", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_V720_BASE_NETWORK_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_V720_BASE_NETWORK_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("glion", "v720", "trinet", "involute", "myconet", "base_networks", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_V720_BASE_NETWORK_BRIDGES)
        finally:
            reopened.close()

    def run_base_network_suite(self) -> GlionBaseNetworkSuiteReport:
        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)

            e_tri = GlionTriNetHybridEngine(db_path=tpath / "tri.sqlite3")
            try:
                r_tri = e_tri.run_hybrid_suite()
            finally:
                e_tri.close()

            e_slp = GlionTriNetSleepConsolidationEngine(db_path=tpath / "slp.sqlite3")
            try:
                r_slp = e_slp.run_sleep_consolidation_suite()
            finally:
                e_slp.close()

            e_inv = GlionInvoluteHybridEngine(db_path=tpath / "inv.sqlite3")
            try:
                r_inv = e_inv.run_involute_hybrid_suite()
            finally:
                e_inv.close()

            e_myc = GlionMycoNetHybridEngine(db_path=tpath / "myc.sqlite3")
            try:
                r_myc = e_myc.run_myconet_hybrid_suite()
            finally:
                e_myc.close()

            e_ana = GlionMycoNetAnastomosisEngine(db_path=tpath / "ana.sqlite3")
            try:
                r_ana = e_ana.run_anastomosis_suite()
            finally:
                e_ana.close()

            e_wnd = GlionMycoNetWoundHealingEngine(db_path=tpath / "wnd.sqlite3")
            try:
                r_wnd = e_wnd.run_wound_healing_suite()
            finally:
                e_wnd.close()

            e_seq = GlionMycoNetSequentialLearningEngine(db_path=tpath / "seq.sqlite3")
            try:
                r_seq = e_seq.run_sequential_learning_suite()
            finally:
                e_seq.close()

        v710_vetoed = r_tri.ethics_hazards_vetoed + r_slp.ethics_hazards_vetoed + r_inv.ethics_hazards_vetoed
        v710_leaks = r_tri.ethics_leaks + r_slp.ethics_leaks + r_inv.ethics_leaks
        v710_integrity = round((r_tri.hybrid_integrity_h + r_slp.sleep_integrity_s + r_inv.involute_integrity_i) / 3.0, 4)
        v710_mean_ia = round(
            (r_tri.intelligence_amplification_ratio + r_slp.sleep_consolidation_ia + r_inv.involute_ia_ratio) / 3.0,
            4,
        )

        myco_vetoed = (
            r_myc.ethics_hazards_vetoed
            + r_ana.ethics_hazards_vetoed
            + r_wnd.ethics_hazards_vetoed
            + r_seq.ethics_hazards_vetoed
        )
        myco_leaks = r_myc.ethics_leaks + r_ana.ethics_leaks + r_wnd.ethics_leaks + r_seq.ethics_leaks
        v720_myco_integrity = round(
            (
                r_myc.myconet_integrity_m
                + r_ana.anastomosis_integrity_a
                + r_wnd.wound_healing_integrity_w
                + r_seq.sequential_learning_integrity_l
            )
            / 4.0,
            4,
        )
        v720_unified_integrity = round(
            (
                r_tri.hybrid_integrity_h
                + r_slp.sleep_integrity_s
                + r_inv.involute_integrity_i
                + r_myc.myconet_integrity_m
                + r_ana.anastomosis_integrity_a
                + r_wnd.wound_healing_integrity_w
                + r_seq.sequential_learning_integrity_l
            )
            / 7.0,
            4,
        )
        v720_unified_mean_ia = round(
            (
                r_tri.intelligence_amplification_ratio
                + r_slp.sleep_consolidation_ia
                + r_inv.involute_ia_ratio
                + r_myc.myconet_ia_ratio
                + r_ana.commons_ia_ratio
                + r_wnd.swarm_ia_ratio
                + r_seq.seq_ia_ratio
            )
            / 7.0,
            4,
        )

        gf2_ok = r_inv.gf2_odd_overwrite_verified and r_inv.gf2_even_involution_verified
        chno_all = r_tri.reef_chno_conserved and r_inv.reef_chno_conserved and r_myc.reef_chno_conserved

        summary_text = (
            f"Glion v7.2.0 Unified Base-Networks (Suite 209): "
            f"v710=(B_net={v710_integrity:.4f}, IA={v710_mean_ia:.4f}), "
            f"myconet=(M={r_myc.myconet_integrity_m:.4f}, A={r_ana.anastomosis_integrity_a:.4f}, "
            f"W={r_wnd.wound_healing_integrity_w:.4f}, L={r_seq.sequential_learning_integrity_l:.4f}, "
            f"Myco_all={v720_myco_integrity:.4f}, TriModal={r_myc.trimodal_consensus_achieved}), "
            f"B_v720={v720_unified_integrity:.4f}, IA_all={v720_unified_mean_ia:.4f}, "
            f"veto={v710_vetoed + myco_vetoed}/14, leaks={v710_leaks + myco_leaks}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return GlionBaseNetworkSuiteReport(
            version="7.2.0",
            trinet_adapters_verified=r_tri.order1_protocol_adapters_verified,
            trinet_cache_o1_bytes=r_tri.trinet_cache_o1_bytes,
            trinet_hybrid_ia=r_tri.intelligence_amplification_ratio,
            sleep_3day_retention=r_slp.consolidated_3day_retention_mean,
            sleep_consolidation_ia=r_slp.sleep_consolidation_ia,
            sleep_zero_forgetting=r_slp.zero_forgetting_all_3_days,
            sleep_poison_blocked=r_slp.poison_traces_blocked,
            involute_cache_o1_bytes=r_inv.involute_cache_o1_bytes,
            involute_gf2_involution_verified=gf2_ok,
            involute_hybrid_ia=r_inv.involute_ia_ratio,
            heterogeneous_consensus_verified=r_inv.heterogeneous_consensus_achieved,
            reef_chno_conserved_all=chno_all,
            total_ethics_hazards_vetoed=v710_vetoed,
            total_ethics_leaks=v710_leaks,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            v710_base_network_integrity=v710_integrity,
            v710_base_network_mean_ia=v710_mean_ia,
            myconet_core_integrity=r_myc.myconet_integrity_m,
            myconet_o1_state_bytes=r_myc.myconet_state_o1_bytes,
            myconet_trimodal_consensus=r_myc.trimodal_consensus_achieved,
            anastomosis_integrity=r_ana.anastomosis_integrity_a,
            anastomosis_mass_err=r_ana.mass_conservation_max_error,
            anastomosis_vcg_blocked=r_ana.incompatible_intruders_blocked,
            wound_healing_integrity=r_wnd.wound_healing_integrity_w,
            wound_blend_ratio=r_wnd.blend_straightness_ratio,
            wound_repop_ratio=r_wnd.clustered_wound_repop_ratio,
            sequential_learning_integrity=r_seq.sequential_learning_integrity_l,
            seq_persistent_uplift=r_seq.persistent_vs_reset_uplift,
            seq_spore_uplift=r_seq.spore_vs_reset_uplift,
            seq_lesion_uplift=r_seq.trained_post_lesion_uplift,
            seq_reversal_shifted=r_seq.reversal_bias_shifted_right,
            v720_myconet_integrity=v720_myco_integrity,
            v720_unified_base_network_integrity=v720_unified_integrity,
            v720_unified_mean_ia=v720_unified_mean_ia,
            v720_total_ethics_hazards_vetoed=v710_vetoed + myco_vetoed,
            v720_total_ethics_leaks=v710_leaks + myco_leaks,
        )

    @classmethod
    def run_demo_snapshot(cls, force_refresh: bool = False) -> Dict[str, Any]:
        if cls._CACHED_SNAPSHOT is not None and not force_refresh:
            return dict(cls._CACHED_SNAPSHOT)
        with tempfile.TemporaryDirectory() as tmp:
            eng = cls(db_path=Path(tmp) / "glion_v720_base_networks.sqlite3")
            try:
                rep = eng.run_base_network_suite()
            finally:
                eng.close()
        snap = asdict(rep)
        cls._CACHED_SNAPSHOT = dict(snap)
        return snap
