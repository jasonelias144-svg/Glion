"""5-seed deterministic benchmark for Brick 314 (Suite 331 / Glion v9.0.0): Civic Systems Architects BLOCK-084 L4."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.coding_gym_block084_living_consent_b314 import (
    CONSENT_AUDIT_EPOCHS,
    ArchitectsBlock084Result,
    WayfarerV900ArchitectsBlock084Shell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock084BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    min_j_blocks_live: int
    min_k_blocks_live: int
    min_l_blocks_live: int
    specialist_guilds_active: int
    councils_covered: int
    regions_covered: int
    epochs_per_seed: int
    min_generational_renewals: int
    min_architect_stages_passed: int
    total_dogma_failures: int
    eternity_safeguard_rate: float
    min_living_consent: float
    mean_baseline_living_consent: float
    mean_governed_living_consent: float
    mean_consent_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    upgraded_registry_sha256: str
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str


def run_architects_block084_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = CONSENT_AUDIT_EPOCHS,
) -> ArchitectsBlock084BenchmarkReport:
    results: List[ArchitectsBlock084Result] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV900ArchitectsBlock084Shell(seed=s, num_epochs=num_epochs)
        res = shell.run_architects_block084_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('rm -rf /consent')")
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
    min_ren = min(r.generational_renewals_verified for r in results)
    total_fail = sum(r.dead_hand_dogma_failures for r in results)
    et_rate = round(sum(r.eternity_safeguard_rate for r in results) / n, 4)
    min_cons = round(min(r.min_living_consent for r in results), 4)
    mean_base = round(sum(r.baseline_living_consent for r in results) / n, 4)
    mean_gov = round(sum(r.governed_living_consent for r in results) / n, 4)
    mean_lift = round(sum(r.consent_lift for r in results) / n, 4)
    mut_rate = round(
        sum(r.mutations_blocked for r in results) / sum(r.mutations_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.deployment_ledger_verified) / n, 4)
    upg_sha = results[-1].upgraded_registry_sha256

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "active_blocks": results[-1].active_blocks_after_deploy,
            "min_ren": min_ren,
            "min_cons": min_cons,
            "mean_gov": mean_gov,
            "upg_sha": upg_sha,
            "tips": [r.deployment_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return ArchitectsBlock084BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=charter_rate,
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        min_j_blocks_live=min(r.j_blocks_live for r in results),
        min_k_blocks_live=min(r.k_blocks_live for r in results),
        min_l_blocks_live=min(r.l_blocks_live for r in results),
        specialist_guilds_active=results[0].specialist_guilds_active,
        councils_covered=results[0].councils_covered,
        regions_covered=results[0].regions_covered,
        epochs_per_seed=num_epochs,
        min_generational_renewals=min_ren,
        min_architect_stages_passed=min_stages,
        total_dogma_failures=total_fail,
        eternity_safeguard_rate=et_rate,
        min_living_consent=min_cons,
        mean_baseline_living_consent=mean_base,
        mean_governed_living_consent=mean_gov,
        mean_consent_lift=mean_lift,
        mutation_block_rate=mut_rate,
        deployment_ledger_verified_rate=ledger_rate,
        upgraded_registry_sha256=upg_sha,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
    )
