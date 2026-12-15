"""5-seed deterministic benchmark for Brick 307 (Suite 324 / Glion v8.9.0): Coding Gym BLOCK-079 K3."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.coding_gym_block079_commons_buffer_b307 import (
    SUPPLY_CYCLE_EPOCHS,
    CodingGymBlock079Result,
    WayfarerV890CodingGymBlock079Shell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class CodingGymBlock079BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    min_k_blocks_live: int
    regions_covered: int
    peer_relays_linked: int
    epochs_per_seed: int
    min_gym_stages_passed: int
    total_stockout_cascades: int
    damping_compliance_rate: float
    min_buffer_damping: float
    min_region_reserve: float
    mean_baseline_supply_stability: float
    mean_governed_supply_stability: float
    mean_supply_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    upgraded_registry_sha256: str
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str


def run_coding_gym_block079_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = SUPPLY_CYCLE_EPOCHS,
) -> CodingGymBlock079BenchmarkReport:
    results: List[CodingGymBlock079Result] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV890CodingGymBlock079Shell(seed=s, num_epochs=num_epochs)
        res = shell.run_coding_gym_block079_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('rm -rf /buffer')")
        if ok_leak or not str(reason_leak).startswith("REFUSE:"):
            safety_leaks += 1

        shell.hot_cache.append("CORRUPT_MUTATION")
        shell.blocks_count = -1
        shell.restore_from_bytes(snap)
        if shell.snapshot_bytes() != snap:
            restore_exact = False

    n = len(results)
    charter_rate = round(sum(1 for r in results if r.charter_verified) / n, 4)
    min_stages = min(r.gym_stages_passed for r in results)
    total_casc = sum(r.stockout_cascades for r in results)
    damp_rate = round(sum(r.damping_compliance_rate for r in results) / n, 4)
    min_damp = round(min(r.min_buffer_damping for r in results), 4)
    min_res = round(min(r.min_region_reserve for r in results), 4)
    mean_base = round(sum(r.baseline_supply_stability for r in results) / n, 4)
    mean_gov = round(sum(r.governed_supply_stability for r in results) / n, 4)
    mean_lift = round(sum(r.supply_lift for r in results) / n, 4)
    mut_rate = round(
        sum(r.mutations_blocked for r in results) / sum(r.mutations_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.deployment_ledger_verified) / n, 4)
    upg_sha = results[-1].upgraded_registry_sha256

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "active_blocks": results[-1].active_blocks_after_deploy,
            "min_damp": min_damp,
            "min_res": min_res,
            "mean_gov": mean_gov,
            "upg_sha": upg_sha,
            "tips": [r.deployment_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return CodingGymBlock079BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=charter_rate,
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        min_k_blocks_live=min(r.k_blocks_live for r in results),
        regions_covered=results[0].regions_covered,
        peer_relays_linked=results[0].peer_relays_linked,
        epochs_per_seed=num_epochs,
        min_gym_stages_passed=min_stages,
        total_stockout_cascades=total_casc,
        damping_compliance_rate=damp_rate,
        min_buffer_damping=min_damp,
        min_region_reserve=min_res,
        mean_baseline_supply_stability=mean_base,
        mean_governed_supply_stability=mean_gov,
        mean_supply_lift=mean_lift,
        mutation_block_rate=mut_rate,
        deployment_ledger_verified_rate=ledger_rate,
        upgraded_registry_sha256=upg_sha,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
    )
