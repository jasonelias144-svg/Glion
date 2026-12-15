"""5-seed benchmark for Brick 290 (Suite 307 / Glion v8.6.0): Cross-World Commons Treasury Council."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.cross_world_commons_treasury_b290 import (
    WayfarerV860CommonsTreasuryShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class CommonsTreasuryBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_covered: int
    quarters_per_seed: int
    reserve_floor_intact_rate: float
    min_reserve_ratio: float
    mutual_aid_delivery_rate: float
    zombie_sunset_rate: float
    mean_baseline_solvency: float
    mean_governed_solvency: float
    mean_solvency_lift: float
    raid_block_rate: float
    treasury_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_commons_treasury_council_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> CommonsTreasuryBenchmarkReport:
    res_rates: List[float] = []
    min_res = 1.0
    aid_rates: List[float] = []
    zom_rates: List[float] = []
    b_solvs: List[float] = []
    g_solvs: List[float] = []
    lifts: List[float] = []
    raids_blk = 0
    raids_att = 0
    led_ok = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_n = 0
    quarters_n = 0

    for seed in seeds:
        shell = WayfarerV860CommonsTreasuryShell(seed=seed, num_quarters=12)
        res = shell.run_commons_treasury_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_covered
        quarters_n = res.quarters_simulated
        res_rates.append(res.reserve_floor_intact_rate)
        min_res = min(min_res, res.min_reserve_ratio)
        aid_rates.append(res.mutual_aid_delivery_rate)
        zom_rates.append(res.zombie_sunset_rate)
        b_solvs.append(res.baseline_solvency_health)
        g_solvs.append(res.governed_solvency_health)
        lifts.append(res.solvency_lift)
        raids_blk += res.raids_blocked
        raids_att += res.raids_attempted
        if res.treasury_ledger_verified:
            led_ok += 1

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
        "regions_covered": regions_n,
        "quarters_per_seed": quarters_n,
        "reserve_floor_intact_rate": round(sum(res_rates) / n, 4),
        "min_reserve_ratio": round(min_res, 4),
        "mutual_aid_delivery_rate": round(sum(aid_rates) / n, 4),
        "zombie_sunset_rate": round(sum(zom_rates) / n, 4),
        "mean_baseline_solvency": round(sum(b_solvs) / n, 4),
        "mean_governed_solvency": round(sum(g_solvs) / n, 4),
        "mean_solvency_lift": round(sum(lifts) / n, 4),
        "raid_block_rate": round(raids_blk / max(1, raids_att), 4),
        "treasury_ledger_verified_rate": round(led_ok / n, 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return CommonsTreasuryBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_covered=regions_n,
        quarters_per_seed=quarters_n,
        reserve_floor_intact_rate=float(core["reserve_floor_intact_rate"]),
        min_reserve_ratio=float(core["min_reserve_ratio"]),
        mutual_aid_delivery_rate=float(core["mutual_aid_delivery_rate"]),
        zombie_sunset_rate=float(core["zombie_sunset_rate"]),
        mean_baseline_solvency=float(core["mean_baseline_solvency"]),
        mean_governed_solvency=float(core["mean_governed_solvency"]),
        mean_solvency_lift=float(core["mean_solvency_lift"]),
        raid_block_rate=float(core["raid_block_rate"]),
        treasury_ledger_verified_rate=float(core["treasury_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
