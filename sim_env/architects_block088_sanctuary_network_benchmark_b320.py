"""5-seed deterministic benchmark for Brick 320 (Suite 337 / Glion v9.1.0): Civic Systems Architects BLOCK-088 M4."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.architects_block088_sanctuary_network_b320 import (
    SANCTUARY_EPOCHS,
    ArchitectsBlock088Result,
    WayfarerV910ArchitectsBlock088Shell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock088BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    min_m_blocks_live: int
    regions_covered: int
    frontier_polities_covered: int
    peer_federations_linked: int
    epochs_per_seed: int
    min_architect_stages_passed: int
    total_care_desert_gaps: int
    zero_gap_rate: float
    min_care_dignity: float
    eternity_clause_locked: bool
    mean_baseline_care_index: float
    mean_governed_care_index: float
    mean_care_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    upgraded_registry_sha256: str
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str


def run_architects_block088_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = SANCTUARY_EPOCHS,
) -> ArchitectsBlock088BenchmarkReport:
    results: List[ArchitectsBlock088Result] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV910ArchitectsBlock088Shell(seed=s, num_epochs=num_epochs)
        res = shell.run_architects_block088_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('rm -rf /sanctuary_commons')")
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
    total_gaps = sum(r.care_desert_gaps for r in results)
    zero_g = round(sum(r.zero_gap_rate for r in results) / n, 4)
    min_dig = round(min(r.min_care_dignity for r in results), 4)
    eternity_ok = all(r.eternity_clause_locked for r in results)
    mean_base = round(sum(r.baseline_care_index for r in results) / n, 4)
    mean_gov = round(sum(r.governed_care_index for r in results) / n, 4)
    mean_lift = round(sum(r.care_lift for r in results) / n, 4)
    mut_rate = round(
        sum(r.mutations_blocked for r in results) / sum(r.mutations_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.deployment_ledger_verified) / n, 4)
    upg_sha = results[-1].upgraded_registry_sha256

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "active_blocks": results[-1].active_blocks_after_deploy,
            "min_dig": min_dig,
            "mean_gov": mean_gov,
            "upg_sha": upg_sha,
            "tips": [r.deployment_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return ArchitectsBlock088BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=charter_rate,
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        min_m_blocks_live=min(r.m_blocks_live for r in results),
        regions_covered=results[0].regions_covered,
        frontier_polities_covered=results[0].frontier_polities_covered,
        peer_federations_linked=results[0].peer_federations_linked,
        epochs_per_seed=num_epochs,
        min_architect_stages_passed=min_stages,
        total_care_desert_gaps=total_gaps,
        zero_gap_rate=zero_g,
        min_care_dignity=min_dig,
        eternity_clause_locked=eternity_ok,
        mean_baseline_care_index=mean_base,
        mean_governed_care_index=mean_gov,
        mean_care_lift=mean_lift,
        mutation_block_rate=mut_rate,
        deployment_ledger_verified_rate=ledger_rate,
        upgraded_registry_sha256=upg_sha,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
    )
