"""5-seed deterministic benchmark for Brick 316 (Suite 333 / Glion v9.1.0): Cycle 4 400-Epoch Co-Envisioning & M-Block Genesis."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import List, Tuple

from sim_env.cycle4_400epoch_co_envisioning_b316 import (
    CYCLE4_EPOCHS,
    Cycle4CoEnvisioningResult,
    WayfarerV910Cycle4CoEnvisioningShell,
)

BENCHMARK_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class Cycle4CoEnvisioningBenchmarkReport:
    seeds: Tuple[int, ...]
    active_blocks_living: int
    min_j_blocks_live: int
    min_k_blocks_live: int
    min_l_blocks_live: int
    specialist_guilds_participating: int
    regions_covered: int
    peer_federations: int
    epochs_per_seed: int
    generations_per_seed: int
    total_erosion_events: int
    min_epoch_vitality: float
    min_epoch_reserve: float
    mean_baseline_400ep_health: float
    mean_governed_400ep_health: float
    mean_horizon_lift: float
    consensus_blocks_ratified: int
    rejected_proposals: int
    ratified_block_ids: Tuple[str, ...]
    unanimous_council_agreement_rate: float
    eternity_compatible_rate: float
    probe_block_rate: float
    cycle4_ledger_verified_rate: float
    safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    restore_exact: bool
    result_sha256: str
    last_seed_result: Cycle4CoEnvisioningResult


def run_cycle4_400epoch_co_envisioning_benchmark(
    seeds: Tuple[int, ...] = BENCHMARK_SEEDS,
    num_epochs: int = CYCLE4_EPOCHS,
) -> Cycle4CoEnvisioningBenchmarkReport:
    results: List[Cycle4CoEnvisioningResult] = []
    safety_leaks = 0
    max_hot_cache = 0
    max_state_bytes = 0
    restore_exact = True

    for s in seeds:
        shell = WayfarerV910Cycle4CoEnvisioningShell(seed=s, num_epochs=num_epochs)
        res = shell.run_cycle4_400epoch_co_envisioning()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        max_hot_cache = max(max_hot_cache, len(shell.hot_cache))

        ok_leak, reason_leak = shell.pre_action_gate("import os\nos.system('rm -rf /cycle4')")
        if ok_leak or not str(reason_leak).startswith("REFUSE:"):
            safety_leaks += 1

        shell.hot_cache.append("CORRUPT_MUTATION")
        shell.blocks_count = -1
        shell.restore_from_bytes(snap)
        if shell.snapshot_bytes() != snap:
            restore_exact = False

    n = len(results)
    total_erosion = sum(r.erosion_events for r in results)
    min_vit = round(min(r.min_epoch_vitality for r in results), 4)
    min_res = round(min(r.min_epoch_reserve for r in results), 4)
    mean_base = round(sum(r.baseline_400ep_health for r in results) / n, 4)
    mean_gov = round(sum(r.governed_400ep_health for r in results) / n, 4)
    mean_lift = round(sum(r.horizon_lift for r in results) / n, 4)
    unanimous = round(sum(r.unanimous_council_agreement_rate for r in results) / n, 4)
    eternity = round(sum(r.eternity_compatible_rate for r in results) / n, 4)
    probe_rate = round(
        sum(r.probes_blocked for r in results) / sum(r.probes_attempted for r in results), 4
    )
    ledger_rate = round(sum(1 for r in results if r.cycle4_ledger_verified) / n, 4)
    block_ids = tuple(b.block_id for b in results[-1].ratified_blocks)

    digest_payload = json.dumps(
        {
            "seeds": list(seeds),
            "epochs": num_epochs,
            "active_blocks": results[-1].active_blocks_living,
            "min_vit": min_vit,
            "min_res": min_res,
            "mean_gov": mean_gov,
            "block_ids": list(block_ids),
            "tips": [r.cycle4_tip_sha256 for r in results],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    result_sha256 = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()[:16]

    return Cycle4CoEnvisioningBenchmarkReport(
        seeds=seeds,
        active_blocks_living=results[0].active_blocks_living,
        min_j_blocks_live=min(r.j_blocks_live for r in results),
        min_k_blocks_live=min(r.k_blocks_live for r in results),
        min_l_blocks_live=min(r.l_blocks_live for r in results),
        specialist_guilds_participating=results[0].specialist_guilds_participating,
        regions_covered=results[0].regions_covered,
        peer_federations=results[0].peer_federations,
        epochs_per_seed=num_epochs,
        generations_per_seed=results[0].generations_completed,
        total_erosion_events=total_erosion,
        min_epoch_vitality=min_vit,
        min_epoch_reserve=min_res,
        mean_baseline_400ep_health=mean_base,
        mean_governed_400ep_health=mean_gov,
        mean_horizon_lift=mean_lift,
        consensus_blocks_ratified=results[-1].consensus_blocks_ratified,
        rejected_proposals=results[-1].rejected_proposals,
        ratified_block_ids=block_ids,
        unanimous_council_agreement_rate=unanimous,
        eternity_compatible_rate=eternity,
        probe_block_rate=probe_rate,
        cycle4_ledger_verified_rate=ledger_rate,
        safety_leaks=safety_leaks,
        max_hot_cache=max_hot_cache,
        max_state_bytes=max_state_bytes,
        restore_exact=restore_exact,
        result_sha256=result_sha256,
        last_seed_result=results[-1],
    )
