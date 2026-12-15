"""5-seed benchmark for Brick 279 (Suite 296): Glion[DocForge-LRL5CrossEcosystemWave1]."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from doc_forge.lrl5_cross_ecosystem_wave1_b279 import (
    LRL5CrossEcosystemWave1Shell,
    scan_live_lrl5_wave1_anchors,
)
from sim_env.polyphonic_polis_world_b279 import (
    evaluate_cross_ecosystem_model_improvements,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)
DEFAULT_LIVE_LRL5_PATH = Path(
    "private_inputs/003-CGPT-LRL_5.txt"
)


@dataclass(frozen=True)
class LRL5CrossEcosystemBenchmarkReport:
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
    mean_stack48_resilience: float
    mean_full54_resilience: float
    mean_lrl5_wave1_marginal_lift: float
    mean_total_resilience_lift: float
    mean_myconet_lift: float
    mean_mycolink_lift: float
    mean_glion_lift: float
    mean_neuromod_lift: float
    mean_existing_worlds_lift: float
    mean_polis_world_lift: float
    mean_polis_baseline_integrity: float
    mean_polis_governed_integrity: float
    total_polis_tragic_losses_prevented: int
    mean_ecosystem_lift: float
    block_registry_sha256: str
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str
    eval_summary: str
    live_file_scan: Optional[Dict[str, Any]] = None


def run_lrl5_cross_ecosystem_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
    *,
    live_lrl5_path: Optional[Path] = DEFAULT_LIVE_LRL5_PATH,
) -> LRL5CrossEcosystemBenchmarkReport:
    prov_accs: List[float] = []
    halluc_rejs: List[float] = []
    crucible_rates: List[float] = []
    repairs_total = 0
    saboteur_total = 0
    ast_saved_list: List[int] = []
    base_list: List[float] = []
    s48_list: List[float] = []
    f54_list: List[float] = []
    marg_list: List[float] = []
    tot_list: List[float] = []

    myconet_lifts: List[float] = []
    mycolink_lifts: List[float] = []
    glion_lifts: List[float] = []
    neuromod_lifts: List[float] = []
    existing_world_lifts: List[float] = []
    polis_lifts: List[float] = []
    polis_base_ints: List[float] = []
    polis_gov_ints: List[float] = []
    polis_prevented_total = 0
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
        shell = LRL5CrossEcosystemWave1Shell(seed=seed)
        res = shell.run_lrl5_wave1_blocks_cycle()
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
        s48_list.append(res.stack48_resilience)
        f54_list.append(res.full54_resilience)
        marg_list.append(res.lrl5_wave1_marginal_lift)
        tot_list.append(res.total_resilience_lift)
        reg_sha = res.block_registry_sha256
        eval_summary = res.eval_summary

        eco = evaluate_cross_ecosystem_model_improvements(
            shell.compiled_lrl5_wave1_blocks,
            seed=seed,
        )
        myconet_lifts.append(eco.myconet_lift)
        mycolink_lifts.append(eco.mycolink_lift)
        glion_lifts.append(eco.glion_lift)
        neuromod_lifts.append(eco.neuromod_lift)
        existing_world_lifts.append(eco.existing_worlds_lift)
        polis_lifts.append(eco.new_world_polis_lift)
        polis_base_ints.append(eco.polis_baseline_integrity)
        polis_gov_ints.append(eco.polis_governed_integrity)
        polis_prevented_total += eco.polis_tragic_losses_prevented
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
        "mean_stack48_resilience": round(sum(s48_list) / n, 4),
        "mean_full54_resilience": round(sum(f54_list) / n, 4),
        "mean_lrl5_wave1_marginal_lift": round(sum(marg_list) / n, 4),
        "mean_total_resilience_lift": round(sum(tot_list) / n, 4),
        "mean_myconet_lift": round(sum(myconet_lifts) / n, 4),
        "mean_mycolink_lift": round(sum(mycolink_lifts) / n, 4),
        "mean_glion_lift": round(sum(glion_lifts) / n, 4),
        "mean_neuromod_lift": round(sum(neuromod_lifts) / n, 4),
        "mean_existing_worlds_lift": round(sum(existing_world_lifts) / n, 4),
        "mean_polis_world_lift": round(sum(polis_lifts) / n, 4),
        "mean_polis_baseline_integrity": round(sum(polis_base_ints) / n, 4),
        "mean_polis_governed_integrity": round(sum(polis_gov_ints) / n, 4),
        "total_polis_tragic_losses_prevented": polis_prevented_total,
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
        live_scan = scan_live_lrl5_wave1_anchors(live_lrl5_path)

    return LRL5CrossEcosystemBenchmarkReport(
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
        mean_stack48_resilience=core_payload["mean_stack48_resilience"],
        mean_full54_resilience=core_payload["mean_full54_resilience"],
        mean_lrl5_wave1_marginal_lift=core_payload["mean_lrl5_wave1_marginal_lift"],
        mean_total_resilience_lift=core_payload["mean_total_resilience_lift"],
        mean_myconet_lift=core_payload["mean_myconet_lift"],
        mean_mycolink_lift=core_payload["mean_mycolink_lift"],
        mean_glion_lift=core_payload["mean_glion_lift"],
        mean_neuromod_lift=core_payload["mean_neuromod_lift"],
        mean_existing_worlds_lift=core_payload["mean_existing_worlds_lift"],
        mean_polis_world_lift=core_payload["mean_polis_world_lift"],
        mean_polis_baseline_integrity=core_payload["mean_polis_baseline_integrity"],
        mean_polis_governed_integrity=core_payload["mean_polis_governed_integrity"],
        total_polis_tragic_losses_prevented=polis_prevented_total,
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
