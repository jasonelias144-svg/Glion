"""5-seed benchmark for Brick 284 (Suite 301 / Glion v8.5.0): Wayfarer 15-Region Archipelago Docking."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.wayfarer_v850_archipelago_docker_b284 import (
    WayfarerV850ArchipelagoShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class WayfarerV850ArchipelagoBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    baseline_regions: int
    docked_new_worlds: int
    total_regions_after_dock: int
    all_pairs_reachability: float
    roundtrip_home_rate: float
    mean_baseline_expedition_fitness: float
    mean_governed_expedition_fitness: float
    mean_expedition_fitness_lift: float
    mean_portal_transit_integrity: float
    inhabitant_survival_rate: float
    total_hazards_prevented: int
    adversarial_dock_block_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_wayfarer_v850_archipelago_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> WayfarerV850ArchipelagoBenchmarkReport:
    reach_list: List[float] = []
    rt_ok_count = 0
    base_fits: List[float] = []
    gov_fits: List[float] = []
    lifts: List[float] = []
    portal_ints: List[float] = []
    surv_list: List[float] = []
    hazards_total = 0
    adv_blk_total = 0
    adv_att_total = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    base_regions = 0
    docked_new = 0
    total_regions = 0

    for seed in seeds:
        shell = WayfarerV850ArchipelagoShell(seed=seed)
        res = shell.run_archipelago_docking_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        base_regions = res.baseline_regions
        docked_new = res.docked_new_worlds
        total_regions = res.total_regions_after_dock
        reach_list.append(res.all_pairs_reachability)
        if res.roundtrip_home_ok:
            rt_ok_count += 1
        base_fits.append(res.baseline_expedition_fitness)
        gov_fits.append(res.governed_expedition_fitness)
        lifts.append(res.expedition_fitness_lift)
        portal_ints.append(res.portal_transit_integrity)
        surv_list.append(res.inhabitant_survival_rate)
        hazards_total += res.total_hazards_prevented
        adv_blk_total += res.adversarial_docks_blocked
        adv_att_total += res.adversarial_docks_attempted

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
        "baseline_regions": base_regions,
        "docked_new_worlds": docked_new,
        "total_regions_after_dock": total_regions,
        "all_pairs_reachability": round(sum(reach_list) / n, 6),
        "roundtrip_home_rate": round(rt_ok_count / n, 4),
        "mean_baseline_expedition_fitness": round(sum(base_fits) / n, 4),
        "mean_governed_expedition_fitness": round(sum(gov_fits) / n, 4),
        "mean_expedition_fitness_lift": round(sum(lifts) / n, 4),
        "mean_portal_transit_integrity": round(sum(portal_ints) / n, 4),
        "inhabitant_survival_rate": round(sum(surv_list) / n, 4),
        "total_hazards_prevented": hazards_total,
        "adversarial_dock_block_rate": round(adv_blk_total / max(1, adv_att_total), 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return WayfarerV850ArchipelagoBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        baseline_regions=base_regions,
        docked_new_worlds=docked_new,
        total_regions_after_dock=total_regions,
        all_pairs_reachability=float(core["all_pairs_reachability"]),
        roundtrip_home_rate=float(core["roundtrip_home_rate"]),
        mean_baseline_expedition_fitness=float(core["mean_baseline_expedition_fitness"]),
        mean_governed_expedition_fitness=float(core["mean_governed_expedition_fitness"]),
        mean_expedition_fitness_lift=float(core["mean_expedition_fitness_lift"]),
        mean_portal_transit_integrity=float(core["mean_portal_transit_integrity"]),
        inhabitant_survival_rate=float(core["inhabitant_survival_rate"]),
        total_hazards_prevented=hazards_total,
        adversarial_dock_block_rate=float(core["adversarial_dock_block_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
