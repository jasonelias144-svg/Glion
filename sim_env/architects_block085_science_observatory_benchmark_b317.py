"""5-seed deterministic benchmark for Brick 317 (Suite 334 / Glion v9.1.0): Civic Systems Architects BLOCK-085 M1."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.architects_block085_science_observatory_b317 import (
    SCIENCE_EPOCHS,
    ArchitectsBlock085Result,
    WayfarerV910ArchitectsBlock085Shell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock085BenchmarkReport:
    seeds: Tuple[int, ...]
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    min_m_blocks_live: int
    stations_covered: int
    peer_observatories_linked: int
    epochs_per_seed: int
    min_architect_stages_passed: int
    total_enclosure_breaches: int
    open_access_rate: float
    min_open_reproducibility: float
    mean_baseline_scientific_openness: float
    mean_governed_scientific_openness: float
    mean_science_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    upgraded_registry_sha256: str
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str


def run_architects_block085_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = SCIENCE_EPOCHS,
) -> ArchitectsBlock085BenchmarkReport:
    results: List[ArchitectsBlock085Result] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV910ArchitectsBlock085Shell(seed=s, num_epochs=num_epochs)
        res = shell.run_architects_block085_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('rm -rf /observatory')")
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
    total_enc = sum(r.enclosure_breaches for r in results)
    open_rate = round(sum(r.open_access_rate for r in results) / n, 4)
    min_repro = round(min(r.min_open_reproducibility for r in results), 4)
    mean_base = round(sum(r.baseline_scientific_openness for r in results) / n, 4)
    mean_gov = round(sum(r.governed_scientific_openness for r in results) / n, 4)
    mean_lift = round(sum(r.science_lift for r in results) / n, 4)
    mut_rate = round(
        sum(r.mutations_blocked for r in results) / sum(r.mutations_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.deployment_ledger_verified) / n, 4)
    upg_sha = results[-1].upgraded_registry_sha256

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "active_blocks": results[-1].active_blocks_after_deploy,
            "min_repro": min_repro,
            "mean_gov": mean_gov,
            "upg_sha": upg_sha,
            "tips": [r.deployment_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return ArchitectsBlock085BenchmarkReport(
        seeds=seeds,
        charter_verified_rate=charter_rate,
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        min_m_blocks_live=min(r.m_blocks_live for r in results),
        stations_covered=results[0].stations_covered,
        peer_observatories_linked=results[0].peer_observatories_linked,
        epochs_per_seed=num_epochs,
        min_architect_stages_passed=min_stages,
        total_enclosure_breaches=total_enc,
        open_access_rate=open_rate,
        min_open_reproducibility=min_repro,
        mean_baseline_scientific_openness=mean_base,
        mean_governed_scientific_openness=mean_gov,
        mean_science_lift=mean_lift,
        mutation_block_rate=mut_rate,
        deployment_ledger_verified_rate=ledger_rate,
        upgraded_registry_sha256=upg_sha,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
    )
