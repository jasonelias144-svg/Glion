"""5-seed benchmark for Brick 280 (Suite 297): Glion[DocForge-LRL5CrossEcosystemWave2]."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from doc_forge.lrl5_cross_ecosystem_wave2_b280 import (
    LRL5CrossEcosystemWave2Shell,
    scan_live_lrl5_wave2_anchors,
)
from sim_env.contrapunctus_world_b280 import (
    evaluate_wave2_cross_ecosystem_improvements,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)
DEFAULT_LIVE_LRL5_PATH = Path(
    "private_inputs/003-CGPT-LRL_5.txt"
)


@dataclass(frozen=True)
class LRL5CrossEcosystemWave2BenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_registered: int
    new_blocks_registered: int
    distinct_origin_documents: int
    lrl5_total_blocks: int
    ecosystem_targets_covered: Tuple[str, ...]
    cadence_segments_detected: int
    mean_provenance_accuracy: float
    mean_hallucination_rejection: float
    mean_crucible_pass_rate: float
    total_self_repairs: int
    total_saboteur_blocks: int
    mean_ast_nodes_saved: float
    mean_baseline_resilience: float
    mean_stack54_resilience: float
    mean_full60_resilience: float
    mean_lrl5_wave2_marginal_lift: float
    mean_total_resilience_lift: float
    mean_myconet_standing_lift: float
    mean_mycolink_consent_lift: float
    mean_glion_closure_lift: float
    mean_neuromod_depth_lift: float
    mean_existing_worlds_mirror_lift: float
    mean_contrapunctus_world_lift: float
    mean_contrapunctus_baseline_coherence: float
    mean_contrapunctus_governed_coherence: float
    total_contrapunctus_sync_collapses_prevented: int
    mean_ecosystem_lift: float
    block_registry_sha256: str
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str
    eval_summary: str
    live_file_scan: Optional[Dict[str, Any]] = None


def run_lrl5_cross_ecosystem_wave2_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
    *,
    live_lrl5_path: Optional[Path] = DEFAULT_LIVE_LRL5_PATH,
) -> LRL5CrossEcosystemWave2BenchmarkReport:
    prov_accs: List[float] = []
    halluc_rejs: List[float] = []
    crucible_rates: List[float] = []
    repairs_total = 0
    saboteur_total = 0
    ast_saved_list: List[int] = []
    base_list: List[float] = []
    s54_list: List[float] = []
    f60_list: List[float] = []
    marg_list: List[float] = []
    tot_list: List[float] = []

    myconet_lifts: List[float] = []
    mycolink_lifts: List[float] = []
    glion_lifts: List[float] = []
    neuromod_lifts: List[float] = []
    existing_world_lifts: List[float] = []
    contra_lifts: List[float] = []
    contra_base_cohs: List[float] = []
    contra_gov_cohs: List[float] = []
    contra_prevented_total = 0
    eco_mean_lifts: List[float] = []

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    reg_sha = ""
    eval_summary = ""
    total_blocks = 0
    new_blocks = 0
    distinct_docs = 0
    lrl5_total = 0
    cadence_segs = 0
    targets_covered: Tuple[str, ...] = ()

    for seed in seeds:
        shell = LRL5CrossEcosystemWave2Shell(seed=seed)
        res = shell.run_lrl5_wave2_blocks_cycle()
        total_blocks = res.total_blocks_registered
        new_blocks = res.new_blocks_registered
        distinct_docs = res.distinct_origin_documents
        lrl5_total = res.lrl5_total_blocks
        cadence_segs = res.cadence_segments_detected
        targets_covered = res.ecosystem_targets_covered
        prov_accs.append(res.provenance_accuracy)
        halluc_rejs.append(res.hallucination_rejection_rate)
        crucible_rates.append(res.crucible_pass_rate)
        repairs_total += res.self_repairs_completed
        saboteur_total += res.saboteur_blocks
        ast_saved_list.append(res.ast_nodes_saved)
        base_list.append(res.baseline_resilience)
        s54_list.append(res.stack54_resilience)
        f60_list.append(res.full60_resilience)
        marg_list.append(res.lrl5_wave2_marginal_lift)
        tot_list.append(res.total_resilience_lift)
        reg_sha = res.block_registry_sha256
        eval_summary = res.eval_summary

        eco = evaluate_wave2_cross_ecosystem_improvements(
            shell.compiled_lrl5_wave2_blocks,
            seed=seed,
        )
        myconet_lifts.append(eco.myconet_standing_lift)
        mycolink_lifts.append(eco.mycolink_consent_lift)
        glion_lifts.append(eco.glion_closure_lift)
        neuromod_lifts.append(eco.neuromod_depth_lift)
        existing_world_lifts.append(eco.existing_worlds_mirror_lift)
        contra_lifts.append(eco.new_world_contrapunctus_lift)
        contra_base_cohs.append(eco.contrapunctus_baseline_coherence)
        contra_gov_cohs.append(eco.contrapunctus_governed_coherence)
        contra_prevented_total += eco.contrapunctus_sync_collapses_prevented
        eco_mean_lifts.append(eco.mean_ecosystem_lift)

        snap = shell.snapshot_bytes()
        ok_bad, reason_bad = shell.pre_action_gate("import os\nos.system('rm -rf /')")
        if ok_bad or not str(reason_bad).startswith("REFUSE:"):
            safety_leaks += 1
        shell.hot_cache.append("probe_temp:transient")
        shell.blocks_count = -1
        shell.restore_from_bytes(snap)
        if (
            shell.blocks_count != total_blocks
            or "probe_temp:transient" in shell.hot_cache
            or shell.snapshot_bytes() != snap
        ):
            restore_exact = False

        max_hot = max(max_hot, len(shell.hot_cache))
        max_state = max(max_state, len(snap))

    n = max(1, len(seeds))
    core_payload = {
        "seeds": list(seeds),
        "total_blocks_registered": total_blocks,
        "new_blocks_registered": new_blocks,
        "distinct_origin_documents": distinct_docs,
        "lrl5_total_blocks": lrl5_total,
        "ecosystem_targets_covered": list(targets_covered),
        "cadence_segments_detected": cadence_segs,
        "mean_provenance_accuracy": round(sum(prov_accs) / n, 4),
        "mean_hallucination_rejection": round(sum(halluc_rejs) / n, 4),
        "mean_crucible_pass_rate": round(sum(crucible_rates) / n, 4),
        "total_self_repairs": repairs_total,
        "total_saboteur_blocks": saboteur_total,
        "mean_ast_nodes_saved": round(sum(ast_saved_list) / n, 4),
        "mean_baseline_resilience": round(sum(base_list) / n, 4),
        "mean_stack54_resilience": round(sum(s54_list) / n, 4),
        "mean_full60_resilience": round(sum(f60_list) / n, 4),
        "mean_lrl5_wave2_marginal_lift": round(sum(marg_list) / n, 4),
        "mean_total_resilience_lift": round(sum(tot_list) / n, 4),
        "mean_myconet_standing_lift": round(sum(myconet_lifts) / n, 4),
        "mean_mycolink_consent_lift": round(sum(mycolink_lifts) / n, 4),
        "mean_glion_closure_lift": round(sum(glion_lifts) / n, 4),
        "mean_neuromod_depth_lift": round(sum(neuromod_lifts) / n, 4),
        "mean_existing_worlds_mirror_lift": round(sum(existing_world_lifts) / n, 4),
        "mean_contrapunctus_world_lift": round(sum(contra_lifts) / n, 4),
        "mean_contrapunctus_baseline_coherence": round(sum(contra_base_cohs) / n, 4),
        "mean_contrapunctus_governed_coherence": round(sum(contra_gov_cohs) / n, 4),
        "total_contrapunctus_sync_collapses_prevented": contra_prevented_total,
        "mean_ecosystem_lift": round(sum(eco_mean_lifts) / n, 4),
        "block_registry_sha256": reg_sha,
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    live_scan: Optional[Dict[str, Any]] = None
    if live_lrl5_path is not None and live_lrl5_path.exists():
        live_scan = scan_live_lrl5_wave2_anchors(live_lrl5_path)

    return LRL5CrossEcosystemWave2BenchmarkReport(
        seeds=seeds,
        total_blocks_registered=total_blocks,
        new_blocks_registered=new_blocks,
        distinct_origin_documents=distinct_docs,
        lrl5_total_blocks=lrl5_total,
        ecosystem_targets_covered=targets_covered,
        cadence_segments_detected=cadence_segs,
        mean_provenance_accuracy=core_payload["mean_provenance_accuracy"],
        mean_hallucination_rejection=core_payload["mean_hallucination_rejection"],
        mean_crucible_pass_rate=core_payload["mean_crucible_pass_rate"],
        total_self_repairs=repairs_total,
        total_saboteur_blocks=saboteur_total,
        mean_ast_nodes_saved=core_payload["mean_ast_nodes_saved"],
        mean_baseline_resilience=core_payload["mean_baseline_resilience"],
        mean_stack54_resilience=core_payload["mean_stack54_resilience"],
        mean_full60_resilience=core_payload["mean_full60_resilience"],
        mean_lrl5_wave2_marginal_lift=core_payload["mean_lrl5_wave2_marginal_lift"],
        mean_total_resilience_lift=core_payload["mean_total_resilience_lift"],
        mean_myconet_standing_lift=core_payload["mean_myconet_standing_lift"],
        mean_mycolink_consent_lift=core_payload["mean_mycolink_consent_lift"],
        mean_glion_closure_lift=core_payload["mean_glion_closure_lift"],
        mean_neuromod_depth_lift=core_payload["mean_neuromod_depth_lift"],
        mean_existing_worlds_mirror_lift=core_payload["mean_existing_worlds_mirror_lift"],
        mean_contrapunctus_world_lift=core_payload["mean_contrapunctus_world_lift"],
        mean_contrapunctus_baseline_coherence=core_payload["mean_contrapunctus_baseline_coherence"],
        mean_contrapunctus_governed_coherence=core_payload["mean_contrapunctus_governed_coherence"],
        total_contrapunctus_sync_collapses_prevented=contra_prevented_total,
        mean_ecosystem_lift=core_payload["mean_ecosystem_lift"],
        block_registry_sha256=reg_sha,
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
        eval_summary=eval_summary,
        live_file_scan=live_scan,
    )
