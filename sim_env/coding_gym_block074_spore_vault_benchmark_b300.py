"""5-seed benchmark for Brick 300 (Suite 317 / Glion v8.8.0): Coding Gym BLOCK-074 DistributedSporeSeedVault."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.coding_gym_block074_spore_vault_b300 import (
    WayfarerV880CodingGymBlock074Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class CodingGymBlock074BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    registry_sha256: str
    upgraded_registry_sha256: str
    regions_covered: int
    epochs_per_seed: int
    min_gym_stages_passed: int
    total_amnesia_events: int
    tri_redundant_rate: float
    min_disjoint_mirrors: int
    mean_baseline_vault_survival: float
    mean_governed_vault_survival: float
    mean_vault_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_coding_gym_block074_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> CodingGymBlock074BenchmarkReport:
    ch_ok = 0
    min_stages = 4
    amnesia_tot = 0
    tri_rates: List[float] = []
    min_mirrors = 99
    b_survs: List[float] = []
    g_survs: List[float] = []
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
        shell = WayfarerV880CodingGymBlock074Shell(seed=seed, num_epochs=12)
        res = shell.run_coding_gym_block074_cycle()
        if res.charter_verified:
            ch_ok += 1
        base_blocks = res.base_blocks
        active_blocks = res.active_blocks_after_deploy
        reg_sha = res.registry_sha256
        upg_sha = res.upgraded_registry_sha256
        regions_n = res.regions_covered
        epochs_n = res.epochs_simulated
        min_stages = min(min_stages, res.gym_stages_passed)
        amnesia_tot += res.amnesia_events
        tri_rates.append(res.tri_redundant_rate)
        min_mirrors = min(min_mirrors, res.min_disjoint_mirrors)
        b_survs.append(res.baseline_vault_survival)
        g_survs.append(res.governed_vault_survival)
        lifts.append(res.vault_lift)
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
        "total_amnesia_events": amnesia_tot,
        "tri_redundant_rate": round(sum(tri_rates) / n, 4),
        "min_disjoint_mirrors": min_mirrors,
        "mean_baseline_vault_survival": round(sum(b_survs) / n, 4),
        "mean_governed_vault_survival": round(sum(g_survs) / n, 4),
        "mean_vault_lift": round(sum(lifts) / n, 4),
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

    return CodingGymBlock074BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=float(core["charter_verified_rate"]),
        base_blocks=base_blocks,
        active_blocks_after_deploy=active_blocks,
        registry_sha256=reg_sha,
        upgraded_registry_sha256=upg_sha,
        regions_covered=regions_n,
        epochs_per_seed=epochs_n,
        min_gym_stages_passed=min_stages,
        total_amnesia_events=amnesia_tot,
        tri_redundant_rate=float(core["tri_redundant_rate"]),
        min_disjoint_mirrors=min_mirrors,
        mean_baseline_vault_survival=float(core["mean_baseline_vault_survival"]),
        mean_governed_vault_survival=float(core["mean_governed_vault_survival"]),
        mean_vault_lift=float(core["mean_vault_lift"]),
        mutation_block_rate=float(core["mutation_block_rate"]),
        deployment_ledger_verified_rate=float(core["deployment_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
