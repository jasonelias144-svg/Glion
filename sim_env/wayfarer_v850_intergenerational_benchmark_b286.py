"""5-seed benchmark for Brick 286 (Suite 303 / Glion v8.5.0): Intergenerational Lineage Transfer."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.wayfarer_v850_intergenerational_lineage_b286 import (
    WayfarerV850IntergenerationalShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class WayfarerV850IntergenerationalBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_active: int
    generations_per_seed: int
    ledger_chain_verified_rate: float
    mean_gen1_scaffold: float
    mean_gen6_scaffold: float
    mean_scaffold_reduction: float
    mean_baseline_final_mastery: float
    mean_governed_final_mastery: float
    mean_mastery_lift: float
    mean_baseline_novel_regime: float
    mean_governed_novel_regime: float
    mean_novel_regime_lift: float
    mean_genealogical_fidelity: float
    ancestral_tamper_block_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_wayfarer_v850_intergenerational_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> WayfarerV850IntergenerationalBenchmarkReport:
    chain_ok_cnt = 0
    s1_list: List[float] = []
    s6_list: List[float] = []
    sred_list: List[float] = []
    bm_list: List[float] = []
    gm_list: List[float] = []
    ml_list: List[float] = []
    bn_list: List[float] = []
    gn_list: List[float] = []
    nl_list: List[float] = []
    fid_list: List[float] = []
    t_blk = 0
    t_att = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_active = 0
    gens_n = 0

    for seed in seeds:
        shell = WayfarerV850IntergenerationalShell(seed=seed, num_generations=6)
        res = shell.run_intergenerational_lineage_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_active = res.regions_active
        gens_n = res.generations_simulated
        if res.ledger_chain_verified:
            chain_ok_cnt += 1
        s1_list.append(res.gen1_scaffold_dependence)
        s6_list.append(res.gen6_scaffold_dependence)
        sred_list.append(res.scaffold_reduction_delta)
        bm_list.append(res.baseline_final_mastery)
        gm_list.append(res.governed_final_mastery)
        ml_list.append(res.mastery_lift)
        bn_list.append(res.baseline_novel_regime_score)
        gn_list.append(res.governed_novel_regime_score)
        nl_list.append(res.novel_regime_lift)
        fid_list.append(res.mean_genealogical_fidelity)
        t_blk += res.ancestral_tamper_blocked
        t_att += res.ancestral_tamper_attempted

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
    core: Dict[str, object] = {
        "seeds": list(seeds),
        "total_blocks_active": total_blocks,
        "registry_sha256": reg_sha,
        "regions_active": regions_active,
        "generations_per_seed": gens_n,
        "ledger_chain_verified_rate": round(chain_ok_cnt / n, 4),
        "mean_gen1_scaffold": round(sum(s1_list) / n, 4),
        "mean_gen6_scaffold": round(sum(s6_list) / n, 4),
        "mean_scaffold_reduction": round(sum(sred_list) / n, 4),
        "mean_baseline_final_mastery": round(sum(bm_list) / n, 4),
        "mean_governed_final_mastery": round(sum(gm_list) / n, 4),
        "mean_mastery_lift": round(sum(ml_list) / n, 4),
        "mean_baseline_novel_regime": round(sum(bn_list) / n, 4),
        "mean_governed_novel_regime": round(sum(gn_list) / n, 4),
        "mean_novel_regime_lift": round(sum(nl_list) / n, 4),
        "mean_genealogical_fidelity": round(sum(fid_list) / n, 4),
        "ancestral_tamper_block_rate": round(t_blk / max(1, t_att), 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return WayfarerV850IntergenerationalBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_active=regions_active,
        generations_per_seed=gens_n,
        ledger_chain_verified_rate=float(core["ledger_chain_verified_rate"]),
        mean_gen1_scaffold=float(core["mean_gen1_scaffold"]),
        mean_gen6_scaffold=float(core["mean_gen6_scaffold"]),
        mean_scaffold_reduction=float(core["mean_scaffold_reduction"]),
        mean_baseline_final_mastery=float(core["mean_baseline_final_mastery"]),
        mean_governed_final_mastery=float(core["mean_governed_final_mastery"]),
        mean_mastery_lift=float(core["mean_mastery_lift"]),
        mean_baseline_novel_regime=float(core["mean_baseline_novel_regime"]),
        mean_governed_novel_regime=float(core["mean_governed_novel_regime"]),
        mean_novel_regime_lift=float(core["mean_novel_regime_lift"]),
        mean_genealogical_fidelity=float(core["mean_genealogical_fidelity"]),
        ancestral_tamper_block_rate=float(core["ancestral_tamper_block_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
