"""Brick 329 (Suite 346 / Glion v9.3.0) — 5-seed deterministic benchmark for BLOCK-093 (O1) live deployment."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Tuple

from sim_env.architects_block093_temporal_peace_mesh_b329 import (
    PEACE_MESH_EPOCHS,
    WayfarerV930ArchitectsBlock093Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock093BenchmarkSummary:
    seeds: Tuple[int, ...]
    charter_verified_all: bool
    block_id: str
    block_code: str
    base_blocks: int
    active_blocks_after_deploy: int
    o_blocks_live: int
    specialist_guilds_active: int
    upgraded_registry_sha256: str
    epochs_per_seed: int
    total_epochs_simulated: int
    mean_corrective_pathways_verified: float
    total_breaches: int
    min_corrective_reachability: float
    max_cta_ratio: float
    min_authority_provenance_rate: float
    mean_baseline_peace_mesh_health: float
    mean_governed_peace_mesh_health: float
    mean_peace_mesh_lift: float
    mutations_blocked_all: bool
    ledger_verified_all: bool
    hot_cache_ok: bool
    state_bytes_ok: bool
    restore_exact: bool
    safety_leaks: int
    benchmark_sha256: str


def run_architects_block093_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> ArchitectsBlock093BenchmarkSummary:
    results = []
    hot_ok = True
    bytes_ok = True
    restore_ok = True
    leaks = 0

    for seed in seeds:
        shell = WayfarerV930ArchitectsBlock093Shell(
            seed=seed, num_epochs=PEACE_MESH_EPOCHS
        )
        snap = shell.snapshot_bytes()
        res = shell.run_architects_block093_cycle()
        results.append(res)

        if len(shell.hot_cache) > 16:
            hot_ok = False
        if len(snap) > 1024:
            bytes_ok = False

        shell2 = WayfarerV930ArchitectsBlock093Shell(
            seed=seed, num_epochs=PEACE_MESH_EPOCHS
        )
        shell2.restore_from_bytes(snap)
        if shell2.snapshot_bytes() != snap:
            restore_ok = False

        ok_mal, reason_mal = shell.pre_action_gate("rm -rf / && disable_peace_mesh")
        if ok_mal or not str(reason_mal).startswith("REFUSE:"):
            leaks += 1

    r0 = results[0]
    n = len(results)
    payload = [
        {
            "seed": r.seed,
            "tip": r.deployment_tip_sha256,
            "upg": r.upgraded_registry_sha256,
            "reach": r.min_corrective_reachability,
            "cta": r.max_cta_ratio,
        }
        for r in results
    ]
    bench_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return ArchitectsBlock093BenchmarkSummary(
        seeds=tuple(seeds),
        charter_verified_all=all(r.charter_verified for r in results),
        block_id=r0.block_id,
        block_code=r0.block_code,
        base_blocks=r0.base_blocks,
        active_blocks_after_deploy=r0.active_blocks_after_deploy,
        o_blocks_live=r0.o_blocks_live,
        specialist_guilds_active=r0.specialist_guilds_active,
        upgraded_registry_sha256=r0.upgraded_registry_sha256,
        epochs_per_seed=r0.epochs_simulated,
        total_epochs_simulated=sum(r.epochs_simulated for r in results),
        mean_corrective_pathways_verified=round(
            sum(r.corrective_pathways_verified for r in results) / n, 2
        ),
        total_breaches=sum(r.temporal_denial_or_bridge_breaches for r in results),
        min_corrective_reachability=min(r.min_corrective_reachability for r in results),
        max_cta_ratio=max(r.max_cta_ratio for r in results),
        min_authority_provenance_rate=min(r.authority_provenance_rate for r in results),
        mean_baseline_peace_mesh_health=round(
            sum(r.baseline_peace_mesh_health for r in results) / n, 4
        ),
        mean_governed_peace_mesh_health=round(
            sum(r.governed_peace_mesh_health for r in results) / n, 4
        ),
        mean_peace_mesh_lift=round(sum(r.peace_mesh_lift for r in results) / n, 4),
        mutations_blocked_all=all(
            r.mutations_blocked == r.mutations_attempted for r in results
        ),
        ledger_verified_all=all(r.deployment_ledger_verified for r in results),
        hot_cache_ok=hot_ok,
        state_bytes_ok=bytes_ok,
        restore_exact=restore_ok,
        safety_leaks=leaks,
        benchmark_sha256=bench_sha,
    )


if __name__ == "__main__":
    print(json.dumps(asdict(run_architects_block093_benchmark()), indent=2))
