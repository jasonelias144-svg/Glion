"""5-seed deterministic benchmark for Brick 311 (Suite 328 / Glion v9.0.0): Civic Systems Architects BLOCK-081 L1."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.coding_gym_block081_deeptime_archive_b311 import (
    ARCHIVE_EPOCHS,
    CodingGymBlock081Result,
    GuildNamingConvocationResult,
    WayfarerV900ArchitectsBlock081Shell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock081BenchmarkReport:
    seeds: Tuple[int, ...]
    guild_name: str
    guild_convocation: GuildNamingConvocationResult
    charter_verified_rate: float
    base_blocks: int
    active_blocks_after_deploy: int
    min_l_blocks_live: int
    vaults_covered: int
    peer_mirrors_linked: int
    epochs_per_seed: int
    min_architect_stages_passed: int
    total_bit_rot_events: int
    zero_rot_compliance_rate: float
    min_heterogeneous_substrates: int
    min_cryptographic_readability: float
    mean_baseline_archival_survival: float
    mean_governed_archival_survival: float
    mean_archival_lift: float
    mutation_block_rate: float
    deployment_ledger_verified_rate: float
    upgraded_registry_sha256: str
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str


def run_architects_block081_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = ARCHIVE_EPOCHS,
) -> ArchitectsBlock081BenchmarkReport:
    results: List[CodingGymBlock081Result] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV900ArchitectsBlock081Shell(seed=s, num_epochs=num_epochs)
        res = shell.run_architects_block081_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('rm -rf /archive')")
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
    total_rot = sum(r.bit_rot_events for r in results)
    zero_rot = round(sum(r.zero_rot_compliance_rate for r in results) / n, 4)
    min_subs = min(r.min_heterogeneous_substrates for r in results)
    min_read = round(min(r.min_cryptographic_readability for r in results), 4)
    mean_base = round(sum(r.baseline_archival_survival for r in results) / n, 4)
    mean_gov = round(sum(r.governed_archival_survival for r in results) / n, 4)
    mean_lift = round(sum(r.archival_lift for r in results) / n, 4)
    mut_rate = round(
        sum(r.mutations_blocked for r in results) / sum(r.mutations_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.deployment_ledger_verified) / n, 4)
    upg_sha = results[-1].upgraded_registry_sha256

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "guild": results[-1].guild_name,
            "active_blocks": results[-1].active_blocks_after_deploy,
            "min_subs": min_subs,
            "min_read": min_read,
            "mean_gov": mean_gov,
            "upg_sha": upg_sha,
            "tips": [r.deployment_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return ArchitectsBlock081BenchmarkReport(
        seeds=seeds,
        guild_name=results[-1].guild_name,
        guild_convocation=results[-1].guild_convocation,
        charter_verified_rate=charter_rate,
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        min_l_blocks_live=min(r.l_blocks_live for r in results),
        vaults_covered=results[0].vaults_covered,
        peer_mirrors_linked=results[0].peer_mirrors_linked,
        epochs_per_seed=num_epochs,
        min_architect_stages_passed=min_stages,
        total_bit_rot_events=total_rot,
        zero_rot_compliance_rate=zero_rot,
        min_heterogeneous_substrates=min_subs,
        min_cryptographic_readability=min_read,
        mean_baseline_archival_survival=mean_base,
        mean_governed_archival_survival=mean_gov,
        mean_archival_lift=mean_lift,
        mutation_block_rate=mut_rate,
        deployment_ledger_verified_rate=ledger_rate,
        upgraded_registry_sha256=upg_sha,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
    )
