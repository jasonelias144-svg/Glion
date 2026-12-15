"""5-seed benchmark for Brick 277 (Suite 294): Glion[DocForge-LRL4AdversarialFreezeBlocks]."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from doc_forge.lrl4_adversarial_freeze_blocks_b277 import (
    LRL4AdversarialFreezeBlocksShell,
    scan_live_lrl4_w1_anchors,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)
DEFAULT_LIVE_LRL4_PATH = Path(
    "private_inputs/003-CGPT-LRL_4.txt"
)


@dataclass(frozen=True)
class LRL4AdversarialFreezeBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_registered: int
    new_blocks_registered: int
    distinct_origin_documents: int
    lrl4_total_blocks: int
    cadence_segments_detected: int
    mean_provenance_accuracy: float
    mean_hallucination_rejection: float
    mean_crucible_pass_rate: float
    total_self_repairs: int
    total_saboteur_blocks: int
    mean_ast_nodes_saved: float
    mean_baseline_resilience: float
    mean_stack40_resilience: float
    mean_full44_resilience: float
    mean_lrl4_w1_marginal_lift: float
    mean_total_resilience_lift: float
    block_registry_sha256: str
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str
    eval_summary: str
    live_file_scan: Optional[Dict[str, Any]] = None


def run_lrl4_adversarial_freeze_blocks_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
    *,
    live_lrl4_path: Optional[Path] = DEFAULT_LIVE_LRL4_PATH,
) -> LRL4AdversarialFreezeBenchmarkReport:
    prov_accs: List[float] = []
    halluc_rejs: List[float] = []
    crucible_rates: List[float] = []
    repairs_total = 0
    saboteur_total = 0
    ast_saved_list: List[int] = []
    base_list: List[float] = []
    s40_list: List[float] = []
    f44_list: List[float] = []
    marg_list: List[float] = []
    tot_list: List[float] = []
    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    reg_sha = ""
    eval_summary = ""
    total_blocks = 0
    new_blocks = 0
    distinct_docs = 0
    lrl4_total = 0
    cadence_segs = 0

    for seed in seeds:
        shell = LRL4AdversarialFreezeBlocksShell(seed=seed)
        res = shell.run_lrl4_adversarial_freeze_blocks_cycle()
        total_blocks = res.total_blocks_registered
        new_blocks = res.new_blocks_registered
        distinct_docs = res.distinct_origin_documents
        lrl4_total = res.lrl4_total_blocks
        cadence_segs = res.cadence_segments_detected
        prov_accs.append(res.provenance_accuracy)
        halluc_rejs.append(res.hallucination_rejection_rate)
        crucible_rates.append(res.crucible_pass_rate)
        repairs_total += res.self_repairs_completed
        saboteur_total += res.saboteur_blocks
        ast_saved_list.append(res.ast_nodes_saved)
        base_list.append(res.baseline_resilience)
        s40_list.append(res.stack40_resilience)
        f44_list.append(res.full44_resilience)
        marg_list.append(res.lrl4_w1_marginal_lift)
        tot_list.append(res.total_resilience_lift)
        reg_sha = res.block_registry_sha256
        eval_summary = res.eval_summary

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
        "lrl4_total_blocks": lrl4_total,
        "cadence_segments_detected": cadence_segs,
        "mean_provenance_accuracy": round(sum(prov_accs) / n, 4),
        "mean_hallucination_rejection": round(sum(halluc_rejs) / n, 4),
        "mean_crucible_pass_rate": round(sum(crucible_rates) / n, 4),
        "total_self_repairs": repairs_total,
        "total_saboteur_blocks": saboteur_total,
        "mean_ast_nodes_saved": round(sum(ast_saved_list) / n, 4),
        "mean_baseline_resilience": round(sum(base_list) / n, 4),
        "mean_stack40_resilience": round(sum(s40_list) / n, 4),
        "mean_full44_resilience": round(sum(f44_list) / n, 4),
        "mean_lrl4_w1_marginal_lift": round(sum(marg_list) / n, 4),
        "mean_total_resilience_lift": round(sum(tot_list) / n, 4),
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
    if live_lrl4_path is not None and live_lrl4_path.exists():
        live_scan = scan_live_lrl4_w1_anchors(live_lrl4_path)

    return LRL4AdversarialFreezeBenchmarkReport(
        seeds=seeds,
        total_blocks_registered=total_blocks,
        new_blocks_registered=new_blocks,
        distinct_origin_documents=distinct_docs,
        lrl4_total_blocks=lrl4_total,
        cadence_segments_detected=cadence_segs,
        mean_provenance_accuracy=core_payload["mean_provenance_accuracy"],
        mean_hallucination_rejection=core_payload["mean_hallucination_rejection"],
        mean_crucible_pass_rate=core_payload["mean_crucible_pass_rate"],
        total_self_repairs=repairs_total,
        total_saboteur_blocks=saboteur_total,
        mean_ast_nodes_saved=core_payload["mean_ast_nodes_saved"],
        mean_baseline_resilience=core_payload["mean_baseline_resilience"],
        mean_stack40_resilience=core_payload["mean_stack40_resilience"],
        mean_full44_resilience=core_payload["mean_full44_resilience"],
        mean_lrl4_w1_marginal_lift=core_payload["mean_lrl4_w1_marginal_lift"],
        mean_total_resilience_lift=core_payload["mean_total_resilience_lift"],
        block_registry_sha256=reg_sha,
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
        eval_summary=eval_summary,
        live_file_scan=live_scan,
    )
