"""5-seed deterministic benchmark for Brick 305 (Suite 322 / Glion v8.9.0): Coding Gym BLOCK-077 K1."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.coding_gym_block077_eco_corridors_b305 import (
    CORRIDOR_EPOCHS,
    CodingGymBlock077Result,
    WayfarerV890CodingGymBlock077Shell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class CodingGymBlock077BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    min_k_blocks_live: int
    regions_covered: int
    peer_borders_linked: int
    epochs_per_seed: int
    min_gym_stages_passed: int
    total_corridor_severances: int
    corridor_continuity_rate: float
    min_biodiversity_continuity: float
    min_region_reserve: float
    mean_baseline_eco_resilience: float
    mean_governed_eco_resilience: float
    mean_eco_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    upgraded_registry_sha256: str
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str


def run_coding_gym_block077_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = CORRIDOR_EPOCHS,
) -> CodingGymBlock077BenchmarkReport:
    results: List[CodingGymBlock077Result] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV890CodingGymBlock077Shell(seed=s, num_epochs=num_epochs)
        res = shell.run_coding_gym_block077_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('cat /etc/shadow')")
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
    total_sev = sum(r.corridor_severances for r in results)
    cont_rate = round(sum(r.corridor_continuity_rate for r in results) / n, 4)
    min_bio = round(min(r.min_biodiversity_continuity for r in results), 4)
    min_res = round(min(r.min_region_reserve for r in results), 4)
    mean_base = round(sum(r.baseline_eco_resilience for r in results) / n, 4)
    mean_gov = round(sum(r.governed_eco_resilience for r in results) / n, 4)
    mean_lift = round(sum(r.eco_lift for r in results) / n, 4)
    mut_rate = round(
        sum(r.mutations_blocked for r in results) / sum(r.mutations_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.deployment_ledger_verified) / n, 4)
    upg_sha = results[-1].upgraded_registry_sha256

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "active_blocks": results[-1].active_blocks_after_deploy,
            "min_bio": min_bio,
            "min_res": min_res,
            "mean_gov": mean_gov,
            "upg_sha": upg_sha,
            "tips": [r.deployment_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return CodingGymBlock077BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=charter_rate,
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        min_k_blocks_live=min(r.k_blocks_live for r in results),
        regions_covered=results[0].regions_covered,
        peer_borders_linked=results[0].peer_borders_linked,
        epochs_per_seed=num_epochs,
        min_gym_stages_passed=min_stages,
        total_corridor_severances=total_sev,
        corridor_continuity_rate=cont_rate,
        min_biodiversity_continuity=min_bio,
        min_region_reserve=min_res,
        mean_baseline_eco_resilience=mean_base,
        mean_governed_eco_resilience=mean_gov,
        mean_eco_lift=mean_lift,
        mutation_block_rate=mut_rate,
        deployment_ledger_verified_rate=ledger_rate,
        upgraded_registry_sha256=upg_sha,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
    )
