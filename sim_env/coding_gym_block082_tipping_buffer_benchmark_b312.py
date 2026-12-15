"""5-seed deterministic benchmark for Brick 312 (Suite 329 / Glion v9.0.0): Civic Systems Architects BLOCK-082 L2."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.coding_gym_block082_tipping_buffer_b312 import (
    TIPPING_EPOCHS,
    ArchitectsBlock082Result,
    WayfarerV900ArchitectsBlock082Shell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock082BenchmarkReport:
    seeds: Tuple[int, ...]
    specialist_guilds_chartered: int
    unilateral_guild_authority_zero: bool
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    min_l_blocks_live: int
    biomes_covered: int
    peer_corridors_linked: int
    epochs_per_seed: int
    min_architect_stages_passed: int
    total_tipping_breaches: int
    min_lead_epochs: int
    min_tipping_stability: float
    min_region_reserve: float
    mean_baseline_climate_stability: float
    mean_governed_climate_stability: float
    mean_climate_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    upgraded_registry_sha256: str
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str


def run_architects_block082_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = TIPPING_EPOCHS,
) -> ArchitectsBlock082BenchmarkReport:
    results: List[ArchitectsBlock082Result] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV900ArchitectsBlock082Shell(seed=s, num_epochs=num_epochs)
        res = shell.run_architects_block082_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('rm -rf /climate_buffer')")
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
    total_breach = sum(r.tipping_breaches for r in results)
    min_lead = min(r.min_lead_epochs for r in results)
    min_stab = round(min(r.min_tipping_stability for r in results), 4)
    min_res = round(min(r.min_region_reserve for r in results), 4)
    mean_base = round(sum(r.baseline_climate_stability for r in results) / n, 4)
    mean_gov = round(sum(r.governed_climate_stability for r in results) / n, 4)
    mean_lift = round(sum(r.climate_lift for r in results) / n, 4)
    mut_rate = round(
        sum(r.mutations_blocked for r in results) / sum(r.mutations_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.deployment_ledger_verified) / n, 4)
    upg_sha = results[-1].upgraded_registry_sha256

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "guilds": results[-1].specialist_guilds_chartered,
            "active_blocks": results[-1].active_blocks_after_deploy,
            "min_lead": min_lead,
            "min_stab": min_stab,
            "min_res": min_res,
            "mean_gov": mean_gov,
            "upg_sha": upg_sha,
            "tips": [r.deployment_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return ArchitectsBlock082BenchmarkReport(
        seeds=seeds,
        specialist_guilds_chartered=results[0].specialist_guilds_chartered,
        unilateral_guild_authority_zero=all(r.unilateral_guild_authority_zero for r in results),
        charter_verified_rate=charter_rate,
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        min_l_blocks_live=min(r.l_blocks_live for r in results),
        biomes_covered=results[0].biomes_covered,
        peer_corridors_linked=results[0].peer_corridors_linked,
        epochs_per_seed=num_epochs,
        min_architect_stages_passed=min_stages,
        total_tipping_breaches=total_breach,
        min_lead_epochs=min_lead,
        min_tipping_stability=min_stab,
        min_region_reserve=min_res,
        mean_baseline_climate_stability=mean_base,
        mean_governed_climate_stability=mean_gov,
        mean_climate_lift=mean_lift,
        mutation_block_rate=mut_rate,
        deployment_ledger_verified_rate=ledger_rate,
        upgraded_registry_sha256=upg_sha,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
    )
