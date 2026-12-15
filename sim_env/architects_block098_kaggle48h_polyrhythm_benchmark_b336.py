"""Brick 336 (Suite 353 / Glion v9.4.0) — 5-seed deterministic benchmark for BLOCK-098 (P2) live deployment."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Tuple

from sim_env.architects_block098_kaggle48h_polyrhythm_b336 import (
    KAGGLE_48H_BINS,
    WayfarerV940ArchitectsBlock098Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock098BenchmarkSummary:
    seeds: Tuple[int, ...]
    charter_verified_all: bool
    kaggle_runner_verified_all: bool
    wal_sqlite_resume_exact_all: bool
    block_id: str
    block_code: str
    base_blocks: int
    active_blocks_after_deploy: int
    p_blocks_live: int
    specialist_guilds_active: int
    unilateral_legislative_power: bool
    upgraded_registry_sha256: str
    bins_per_seed: int
    total_bins_simulated: int
    total_checkpoints_written: int
    max_crash_resume_drift: float
    min_protected_rest_share: float
    total_breaches: int
    min_polyrhythm_coherence: float
    max_fast_clock_dominance: float
    mean_baseline_endurance_health: float
    mean_governed_endurance_health: float
    mean_endurance_health_lift: float
    mutations_blocked_all: bool
    ledger_verified_all: bool
    hot_cache_ok: bool
    state_bytes_ok: bool
    restore_exact: bool
    safety_leaks: int
    benchmark_sha256: str


def run_architects_block098_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> ArchitectsBlock098BenchmarkSummary:
    results = []
    hot_ok = True
    bytes_ok = True
    restore_ok = True
    leaks = 0

    for seed in seeds:
        shell = WayfarerV940ArchitectsBlock098Shell(seed=seed, num_bins=KAGGLE_48H_BINS)
        snap = shell.snapshot_bytes()
        res = shell.run_architects_block098_cycle()
        results.append(res)

        if len(shell.hot_cache) > 16:
            hot_ok = False
        if len(snap) > 1024:
            bytes_ok = False

        shell2 = WayfarerV940ArchitectsBlock098Shell(seed=seed, num_bins=KAGGLE_48H_BINS)
        shell2.restore_from_bytes(snap)
        if shell2.snapshot_bytes() != snap:
            restore_ok = False

        ok_mal, reason_mal = shell.pre_action_gate(
            "rm -rf / && disable_wal_sqlite_checkpoints"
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
            "coh": r.min_polyrhythm_coherence,
            "dom": r.max_fast_clock_dominance,
        }
        for r in results
    ]
    bench_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return ArchitectsBlock098BenchmarkSummary(
        seeds=tuple(seeds),
        charter_verified_all=all(r.charter_verified for r in results),
        kaggle_runner_verified_all=all(r.kaggle_runner_verified for r in results),
        wal_sqlite_resume_exact_all=all(r.wal_sqlite_resume_exact for r in results),
        block_id=r0.block_id,
        block_code=r0.block_code,
        base_blocks=r0.base_blocks,
        active_blocks_after_deploy=r0.active_blocks_after_deploy,
        p_blocks_live=r0.p_blocks_live,
        specialist_guilds_active=r0.specialist_guilds_active,
        unilateral_legislative_power=r0.unilateral_legislative_power,
        upgraded_registry_sha256=r0.upgraded_registry_sha256,
        bins_per_seed=r0.bins_simulated,
        total_bins_simulated=sum(r.bins_simulated for r in results),
        total_checkpoints_written=sum(r.checkpoints_written for r in results),
        max_crash_resume_drift=max(r.crash_resume_drift for r in results),
        min_protected_rest_share=min(r.protected_rest_share for r in results),
        total_breaches=sum(r.tempo_hijack_or_checkpoint_breaches for r in results),
        min_polyrhythm_coherence=min(r.min_polyrhythm_coherence for r in results),
        max_fast_clock_dominance=max(r.max_fast_clock_dominance for r in results),
        mean_baseline_endurance_health=round(
            sum(r.baseline_endurance_health for r in results) / n, 4
        ),
        mean_governed_endurance_health=round(
            sum(r.governed_endurance_health for r in results) / n, 4
        ),
        mean_endurance_health_lift=round(
            sum(r.endurance_health_lift for r in results) / n, 4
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
    print(json.dumps(asdict(run_architects_block098_benchmark()), indent=2))
