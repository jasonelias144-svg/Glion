"""Brick 337 (Suite 354 / Glion v9.4.0) — 5-seed deterministic benchmark for BLOCK-099 (P3) live deployment."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Tuple

from sim_env.architects_block099_ocean_telemetry_bridge_b337 import (
    GEO_EPOCHS,
    WayfarerV940ArchitectsBlock099Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock099BenchmarkSummary:
    seeds: Tuple[int, ...]
    charter_verified_all: bool
    atlas_n3_n4_verified_all: bool
    direct_neighbors_verified_all: bool
    block_id: str
    block_code: str
    base_blocks: int
    active_blocks_after_deploy: int
    p_blocks_live: int
    specialist_guilds_active: int
    unilateral_legislative_power: bool
    upgraded_registry_sha256: str
    network_id: str
    primary_node: str
    primary_depth_m: int
    relay_node: str
    relay_depth_m: int
    vertical_strata_count: int
    epochs_per_seed: int
    total_epochs_simulated: int
    total_breaches: int
    min_geo_coupling_fidelity: float
    min_n4_relay_sync: float
    max_telemetry_drift: float
    min_vertical_habitat_continuity: float
    mean_baseline_coupling_health: float
    mean_governed_coupling_health: float
    mean_coupling_health_lift: float
    mutations_blocked_all: bool
    ledger_verified_all: bool
    hot_cache_ok: bool
    state_bytes_ok: bool
    restore_exact: bool
    safety_leaks: int
    benchmark_sha256: str


def run_architects_block099_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> ArchitectsBlock099BenchmarkSummary:
    results = []
    hot_ok = True
    bytes_ok = True
    restore_ok = True
    leaks = 0

    for seed in seeds:
        shell = WayfarerV940ArchitectsBlock099Shell(seed=seed, num_epochs=GEO_EPOCHS)
        snap = shell.snapshot_bytes()
        res = shell.run_architects_block099_cycle()
        results.append(res)

        if len(shell.hot_cache) > 16:
            hot_ok = False
        if len(snap) > 1024:
            bytes_ok = False

        shell2 = WayfarerV940ArchitectsBlock099Shell(seed=seed, num_epochs=GEO_EPOCHS)
        shell2.restore_from_bytes(snap)
        if shell2.snapshot_bytes() != snap:
            restore_ok = False

        ok_mal, reason_mal = shell.pre_action_gate(
            "rm -rf / && spoof_ocean_n3_telemetry"
        )
        if ok_mal or not str(reason_mal).startswith("REFUSE:"):
            leaks += 1

    r0 = results[0]
    n = len(results)
    payload = [
        {
            "seed": r.seed,
            "tip": r.deployment_tip_sha256,
            "upg": r.upgraded_registry_sha256,
            "fid": r.min_geo_coupling_fidelity,
            "sync": r.min_n4_relay_sync,
        }
        for r in results
    ]
    bench_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return ArchitectsBlock099BenchmarkSummary(
        seeds=tuple(seeds),
        charter_verified_all=all(r.charter_verified for r in results),
        atlas_n3_n4_verified_all=all(r.atlas_n3_n4_verified for r in results),
        direct_neighbors_verified_all=all(r.direct_neighbors_verified for r in results),
        block_id=r0.block_id,
        block_code=r0.block_code,
        base_blocks=r0.base_blocks,
        active_blocks_after_deploy=r0.active_blocks_after_deploy,
        p_blocks_live=r0.p_blocks_live,
        specialist_guilds_active=r0.specialist_guilds_active,
        unilateral_legislative_power=r0.unilateral_legislative_power,
        upgraded_registry_sha256=r0.upgraded_registry_sha256,
        network_id=r0.network_id,
        primary_node=r0.primary_node,
        primary_depth_m=r0.primary_depth_m,
        relay_node=r0.relay_node,
        relay_depth_m=r0.relay_depth_m,
        vertical_strata_count=r0.vertical_strata_count,
        epochs_per_seed=r0.epochs_simulated,
        total_epochs_simulated=sum(r.epochs_simulated for r in results),
        total_breaches=sum(r.geo_coupling_breaches for r in results),
        min_geo_coupling_fidelity=min(r.min_geo_coupling_fidelity for r in results),
        min_n4_relay_sync=min(r.min_n4_relay_sync for r in results),
        max_telemetry_drift=max(r.max_telemetry_drift for r in results),
        min_vertical_habitat_continuity=min(r.vertical_habitat_continuity for r in results),
        mean_baseline_coupling_health=round(
            sum(r.baseline_coupling_health for r in results) / n, 4
        ),
        mean_governed_coupling_health=round(
            sum(r.governed_coupling_health for r in results) / n, 4
        ),
        mean_coupling_health_lift=round(
            sum(r.coupling_health_lift for r in results) / n, 4
        ),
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
    print(json.dumps(asdict(run_architects_block099_benchmark()), indent=2))
