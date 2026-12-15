"""5-seed benchmark for Brick 299 (Suite 316 / Glion v8.8.0): Coding Gym BLOCK-073 AdaptiveThermalCommonsGrid."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.coding_gym_block073_thermal_grid_b299 import (
    WayfarerV880CodingGymBlock073Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class CodingGymBlock073BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    registry_sha256: str
    upgraded_registry_sha256: str
    regions_covered: int
    epochs_per_seed: int
    min_gym_stages_passed: int
    total_blackouts: int
    corridor_balance_rate: float
    min_region_reserve: float
    mean_baseline_thermal_stability: float
    mean_governed_thermal_stability: float
    mean_thermal_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_coding_gym_block073_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> CodingGymBlock073BenchmarkReport:
    ch_ok = 0
    min_stages = 4
    blackouts_tot = 0
    bal_rates: List[float] = []
    min_res = 1.0
    b_stabs: List[float] = []
    g_stabs: List[float] = []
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
    reg_sha = ""
    upg_sha = ""
    regions_n = 0
    epochs_n = 0

    for seed in seeds:
        shell = WayfarerV880CodingGymBlock073Shell(seed=seed, num_epochs=16)
        res = shell.run_coding_gym_block073_cycle()
        if res.charter_verified:
            ch_ok += 1
        base_blocks = res.base_blocks
        active_blocks = res.active_blocks_after_deploy
        reg_sha = res.registry_sha256
        upg_sha = res.upgraded_registry_sha256
        regions_n = res.regions_covered
        epochs_n = res.epochs_simulated
        min_stages = min(min_stages, res.gym_stages_passed)
        blackouts_tot += res.blackouts
        bal_rates.append(res.corridor_balance_rate)
        min_res = min(min_res, res.min_region_reserve)
        b_stabs.append(res.baseline_thermal_stability)
        g_stabs.append(res.governed_thermal_stability)
        lifts.append(res.thermal_lift)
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
        "registry_sha256": reg_sha,
        "upgraded_registry_sha256": upg_sha,
        "regions_covered": regions_n,
        "epochs_per_seed": epochs_n,
        "min_gym_stages_passed": min_stages,
        "total_blackouts": blackouts_tot,
        "corridor_balance_rate": round(sum(bal_rates) / n, 4),
        "min_region_reserve": round(min_res, 4),
        "mean_baseline_thermal_stability": round(sum(b_stabs) / n, 4),
        "mean_governed_thermal_stability": round(sum(g_stabs) / n, 4),
        "mean_thermal_lift": round(sum(lifts) / n, 4),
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

    return CodingGymBlock073BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=float(core["charter_verified_rate"]),
        base_blocks=base_blocks,
        active_blocks_after_deploy=active_blocks,
        registry_sha256=reg_sha,
        upgraded_registry_sha256=upg_sha,
        regions_covered=regions_n,
        epochs_per_seed=epochs_n,
        min_gym_stages_passed=min_stages,
        total_blackouts=blackouts_tot,
        corridor_balance_rate=float(core["corridor_balance_rate"]),
        min_region_reserve=float(core["min_region_reserve"]),
        mean_baseline_thermal_stability=float(core["mean_baseline_thermal_stability"]),
        mean_governed_thermal_stability=float(core["mean_governed_thermal_stability"]),
        mean_thermal_lift=float(core["mean_thermal_lift"]),
        mutation_block_rate=float(core["mutation_block_rate"]),
        deployment_ledger_verified_rate=float(core["deployment_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
