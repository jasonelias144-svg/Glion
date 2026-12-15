"""5-seed deterministic benchmark for Brick 313 (Suite 330 / Glion v9.0.0): Civic Systems Architects BLOCK-083 L3."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.coding_gym_block083_frontier_onboarding_b313 import (
    ONBOARDING_EPOCHS,
    ArchitectsBlock083Result,
    WayfarerV900ArchitectsBlock083Shell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock083BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    min_l_blocks_live: int
    frontier_polities_onboarded: int
    regions_covered: int
    epochs_per_seed: int
    min_architect_stages_passed: int
    total_second_class_violations: int
    eternity_parity_rate: float
    min_equity_parity: float
    min_region_reserve: float
    mean_baseline_onboarding_equity: float
    mean_governed_onboarding_equity: float
    mean_equity_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    upgraded_registry_sha256: str
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str


def run_architects_block083_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = ONBOARDING_EPOCHS,
) -> ArchitectsBlock083BenchmarkReport:
    results: List[ArchitectsBlock083Result] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV900ArchitectsBlock083Shell(seed=s, num_epochs=num_epochs)
        res = shell.run_architects_block083_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('rm -rf /frontier')")
        if ok_leak or not str(reason_leak).startswith("REFUSE:"):
            safety_leaks += 1

        shell.hot_cache.append("CORRUPT_MUTATION")
        shell.blocks_count = -1
        shell.restore_from_bytes(snap)
        if shell.snapshot_bytes() != snap:
            restore_exact = False

    n = len(results)
    charter_rate = round(sum(1 for r in results if r.charter_verified) / n, 4)
    min_stages = min(r.architect_stages_passed for r in results)
    total_viol = sum(r.second_class_tier_violations for r in results)
    et_rate = round(sum(r.eternity_parity_rate for r in results) / n, 4)
    min_par = round(min(r.min_equity_parity for r in results), 4)
    min_res = round(min(r.min_region_reserve for r in results), 4)
    mean_base = round(sum(r.baseline_onboarding_equity for r in results) / n, 4)
    mean_gov = round(sum(r.governed_onboarding_equity for r in results) / n, 4)
    mean_lift = round(sum(r.equity_lift for r in results) / n, 4)
    mut_rate = round(
        sum(r.mutations_blocked for r in results) / sum(r.mutations_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.deployment_ledger_verified) / n, 4)
    upg_sha = results[-1].upgraded_registry_sha256

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "active_blocks": results[-1].active_blocks_after_deploy,
            "min_par": min_par,
            "min_res": min_res,
            "mean_gov": mean_gov,
            "upg_sha": upg_sha,
            "tips": [r.deployment_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return ArchitectsBlock083BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=charter_rate,
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        min_l_blocks_live=min(r.l_blocks_live for r in results),
        frontier_polities_onboarded=results[0].frontier_polities_onboarded,
        regions_covered=results[0].regions_covered,
        epochs_per_seed=num_epochs,
        min_architect_stages_passed=min_stages,
        total_second_class_violations=total_viol,
        eternity_parity_rate=et_rate,
        min_equity_parity=min_par,
        min_region_reserve=min_res,
        mean_baseline_onboarding_equity=mean_base,
        mean_governed_onboarding_equity=mean_gov,
        mean_equity_lift=mean_lift,
        mutation_block_rate=mut_rate,
        deployment_ledger_verified_rate=ledger_rate,
        upgraded_registry_sha256=upg_sha,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
    )
