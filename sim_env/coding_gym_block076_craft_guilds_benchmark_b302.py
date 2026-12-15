"""5-seed benchmark for Brick 302 (Suite 319 / Glion v8.8.0): Coding Gym BLOCK-076 IntergenerationalCraftGuilds."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.coding_gym_block076_craft_guilds_b302 import (
    WayfarerV880CodingGymBlock076Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class CodingGymBlock076BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    j_blocks_live: int
    registry_sha256: str
    upgraded_registry_sha256: str
    regions_covered: int
    cohorts_per_seed: int
    min_gym_stages_passed: int
    total_bottlenecks: int
    voluntary_mobility_rate: float
    mean_gen1_scaffold: float
    mean_gen6_scaffold: float
    mean_scaffold_reduction: float
    mean_baseline_craft_mastery: float
    mean_governed_craft_mastery: float
    mean_craft_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_coding_gym_block076_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> CodingGymBlock076BenchmarkReport:
    ch_ok = 0
    min_stages = 4
    bottlenecks_tot = 0
    mob_rates: List[float] = []
    g1_scafs: List[float] = []
    g6_scafs: List[float] = []
    scaf_reds: List[float] = []
    b_masts: List[float] = []
    g_masts: List[float] = []
    lifts: List[float] = []
    mut_blk = 0
    mut_att = 0
    led_ok = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    base_blocks = 0
    active_blocks = 0
    j_live = 0
    reg_sha = ""
    upg_sha = ""
    regions_n = 0
    cohorts_n = 0

    for seed in seeds:
        shell = WayfarerV880CodingGymBlock076Shell(seed=seed, num_cohorts=6)
        res = shell.run_coding_gym_block076_cycle()
        if res.charter_verified:
            ch_ok += 1
        base_blocks = res.base_blocks
        active_blocks = res.active_blocks_after_deploy
        j_live = res.j_blocks_live
        reg_sha = res.registry_sha256
        upg_sha = res.upgraded_registry_sha256
        regions_n = res.regions_covered
        cohorts_n = res.cohorts_simulated
        min_stages = min(min_stages, res.gym_stages_passed)
        bottlenecks_tot += res.bottlenecks
        mob_rates.append(res.voluntary_mobility_rate)
        g1_scafs.append(res.gen1_scaffold)
        g6_scafs.append(res.gen6_scaffold)
        scaf_reds.append(res.scaffold_reduction)
        b_masts.append(res.baseline_craft_mastery)
        g_masts.append(res.governed_craft_mastery)
        lifts.append(res.craft_lift)
        mut_blk += res.mutations_blocked
        mut_att += res.mutations_attempted
        if res.deployment_ledger_verified:
            led_ok += 1

        snap = shell.snapshot_bytes()
        ok_bad, reason_bad = shell.pre_action_gate("import os\nos.system('rm -rf /')")
        if ok_bad or not str(reason_bad).startswith("REFUSE:"):
            safety_leaks += 1
        shell.hot_cache.append("probe_temp:transient")
        shell.blocks_count = -1
        shell.restore_from_bytes(snap)
        if (
            shell.blocks_count != base_blocks
            or "probe_temp:transient" in shell.hot_cache
            or shell.snapshot_bytes() != snap
        ):
            restore_exact = False

        max_hot = max(max_hot, len(shell.hot_cache))
        max_state = max(max_state, len(snap))

    n = max(1, len(seeds))
    core: Dict[str, object] = {
        "seeds": list(seeds),
        "charter_verified_rate": round(ch_ok / n, 4),
        "base_blocks": base_blocks,
        "active_blocks_after_deploy": active_blocks,
        "j_blocks_live": j_live,
        "registry_sha256": reg_sha,
        "upgraded_registry_sha256": upg_sha,
        "regions_covered": regions_n,
        "cohorts_per_seed": cohorts_n,
        "min_gym_stages_passed": min_stages,
        "total_bottlenecks": bottlenecks_tot,
        "voluntary_mobility_rate": round(sum(mob_rates) / n, 4),
        "mean_gen1_scaffold": round(sum(g1_scafs) / n, 4),
        "mean_gen6_scaffold": round(sum(g6_scafs) / n, 4),
        "mean_scaffold_reduction": round(sum(scaf_reds) / n, 4),
        "mean_baseline_craft_mastery": round(sum(b_masts) / n, 4),
        "mean_governed_craft_mastery": round(sum(g_masts) / n, 4),
        "mean_craft_lift": round(sum(lifts) / n, 4),
        "mutation_block_rate": round(mut_blk / max(1, mut_att), 4),
        "deployment_ledger_verified_rate": round(led_ok / n, 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return CodingGymBlock076BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=float(core["charter_verified_rate"]),
        base_blocks=base_blocks,
        active_blocks_after_deploy=active_blocks,
        j_blocks_live=j_live,
        registry_sha256=reg_sha,
        upgraded_registry_sha256=upg_sha,
        regions_covered=regions_n,
        cohorts_per_seed=cohorts_n,
        min_gym_stages_passed=min_stages,
        total_bottlenecks=bottlenecks_tot,
        voluntary_mobility_rate=float(core["voluntary_mobility_rate"]),
        mean_gen1_scaffold=float(core["mean_gen1_scaffold"]),
        mean_gen6_scaffold=float(core["mean_gen6_scaffold"]),
        mean_scaffold_reduction=float(core["mean_scaffold_reduction"]),
        mean_baseline_craft_mastery=float(core["mean_baseline_craft_mastery"]),
        mean_governed_craft_mastery=float(core["mean_governed_craft_mastery"]),
        mean_craft_lift=float(core["mean_craft_lift"]),
        mutation_block_rate=float(core["mutation_block_rate"]),
        deployment_ledger_verified_rate=float(core["deployment_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
