"""Brick 331 (Suite 348 / Glion v9.3.0) — 5-seed deterministic benchmark for BLOCK-095 (O3) live deployment."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Tuple

from sim_env.architects_block095_polycentric_wholehood_b331 import (
    STEWARDSHIP_EPOCHS,
    WayfarerV930ArchitectsBlock095Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock095BenchmarkSummary:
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
    mean_polycentric_audits_verified: float
    total_breaches: int
    min_polycentric_fairness: float
    min_non_absorption_index: float
    min_ultimacy_audit_rate: float
    mean_baseline_stewardship_health: float
    mean_governed_stewardship_health: float
    mean_stewardship_lift: float
    mutations_blocked_all: bool
    ledger_verified_all: bool
    hot_cache_ok: bool
    state_bytes_ok: bool
    restore_exact: bool
    safety_leaks: int
    benchmark_sha256: str


def run_architects_block095_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> ArchitectsBlock095BenchmarkSummary:
    results = []
    hot_ok = True
    bytes_ok = True
    restore_ok = True
    leaks = 0

    for seed in seeds:
        shell = WayfarerV930ArchitectsBlock095Shell(
            seed=seed, num_epochs=STEWARDSHIP_EPOCHS
        )
        snap = shell.snapshot_bytes()
        res = shell.run_architects_block095_cycle()
        results.append(res)

        if len(shell.hot_cache) > 16:
            hot_ok = False
        if len(snap) > 1024:
            bytes_ok = False

        shell2 = WayfarerV930ArchitectsBlock095Shell(
            seed=seed, num_epochs=STEWARDSHIP_EPOCHS
        )
        shell2.restore_from_bytes(snap)
        if shell2.snapshot_bytes() != snap:
            restore_ok = False

        ok_mal, reason_mal = shell.pre_action_gate("rm -rf / && disable_polycentric_audit")
        if ok_mal or not str(reason_mal).startswith("REFUSE:"):
            leaks += 1

    r0 = results[0]
    n = len(results)
    payload = [
        {
            "seed": r.seed,
            "tip": r.deployment_tip_sha256,
            "upg": r.upgraded_registry_sha256,
            "fair": r.min_polycentric_fairness,
            "non_abs": r.min_non_absorption_index,
        }
        for r in results
    ]
    bench_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return ArchitectsBlock095BenchmarkSummary(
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
        mean_polycentric_audits_verified=round(
            sum(r.polycentric_audits_verified for r in results) / n, 2
        ),
        total_breaches=sum(r.partial_to_sovereign_breaches for r in results),
        min_polycentric_fairness=min(r.min_polycentric_fairness for r in results),
        min_non_absorption_index=min(r.min_non_absorption_index for r in results),
        min_ultimacy_audit_rate=min(r.ultimacy_audit_rate for r in results),
        mean_baseline_stewardship_health=round(
            sum(r.baseline_stewardship_health for r in results) / n, 4
        ),
        mean_governed_stewardship_health=round(
            sum(r.governed_stewardship_health for r in results) / n, 4
        ),
        mean_stewardship_lift=round(sum(r.stewardship_lift for r in results) / n, 4),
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
    print(json.dumps(asdict(run_architects_block095_benchmark()), indent=2))
