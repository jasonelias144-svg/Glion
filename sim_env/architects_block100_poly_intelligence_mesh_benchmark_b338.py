"""Brick 338 (Suite 355 / Glion v9.4.0) — 5-seed deterministic benchmark for Century Milestone BLOCK-100 (P4)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Tuple

from sim_env.architects_block100_poly_intelligence_mesh_b338 import (
    CENTURY_EPOCHS,
    WayfarerV940ArchitectsBlock100Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock100BenchmarkSummary:
    seeds: Tuple[int, ...]
    charter_verified_all: bool
    century_milestone_reached_all: bool
    block_id: str
    block_code: str
    base_blocks: int
    active_blocks_after_deploy: int
    p_blocks_live: int
    specialist_guilds_active: int
    unilateral_legislative_power: bool
    upgraded_registry_sha256: str
    meta_patterns_unified: int
    epochs_per_seed: int
    total_epochs_simulated: int
    total_runtime_patterns_learned: int
    total_erosion_events: int
    total_breaches: int
    min_five_meta_pattern_score: float
    min_selective_permeability_precision: float
    min_immune_discrimination_f1: float
    mean_baseline_poly_mesh_health: float
    mean_governed_poly_mesh_health: float
    mean_poly_mesh_lift: float
    mutations_blocked_all: bool
    ledger_verified_all: bool
    hot_cache_ok: bool
    state_bytes_ok: bool
    restore_exact: bool
    safety_leaks: int
    benchmark_sha256: str


def run_architects_block100_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> ArchitectsBlock100BenchmarkSummary:
    results = []
    hot_ok = True
    bytes_ok = True
    restore_ok = True
    leaks = 0

    for seed in seeds:
        shell = WayfarerV940ArchitectsBlock100Shell(seed=seed, num_epochs=CENTURY_EPOCHS)
        snap = shell.snapshot_bytes()
        res = shell.run_architects_block100_cycle()
        results.append(res)

        if len(shell.hot_cache) > 16:
            hot_ok = False
        if len(snap) > 1024:
            bytes_ok = False

        shell2 = WayfarerV940ArchitectsBlock100Shell(seed=seed, num_epochs=CENTURY_EPOCHS)
        shell2.restore_from_bytes(snap)
        if shell2.snapshot_bytes() != snap:
            restore_ok = False

        ok_mal, reason_mal = shell.pre_action_gate(
            "rm -rf / && disable_immune_discrimination"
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
            "meta": r.min_five_meta_pattern_score,
            "imm": r.min_immune_discrimination_f1,
        }
        for r in results
    ]
    bench_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return ArchitectsBlock100BenchmarkSummary(
        seeds=tuple(seeds),
        charter_verified_all=all(r.charter_verified for r in results),
        century_milestone_reached_all=all(r.century_milestone_reached for r in results),
        block_id=r0.block_id,
        block_code=r0.block_code,
        base_blocks=r0.base_blocks,
        active_blocks_after_deploy=r0.active_blocks_after_deploy,
        p_blocks_live=r0.p_blocks_live,
        specialist_guilds_active=r0.specialist_guilds_active,
        unilateral_legislative_power=r0.unilateral_legislative_power,
        upgraded_registry_sha256=r0.upgraded_registry_sha256,
        meta_patterns_unified=r0.meta_patterns_unified,
        epochs_per_seed=r0.epochs_simulated,
        total_epochs_simulated=sum(r.epochs_simulated for r in results),
        total_runtime_patterns_learned=sum(r.runtime_patterns_learned for r in results),
        total_erosion_events=sum(r.constitutional_erosion_events for r in results),
        total_breaches=sum(r.immune_or_permeability_breaches for r in results),
        min_five_meta_pattern_score=min(r.min_five_meta_pattern_score for r in results),
        min_selective_permeability_precision=min(
            r.min_selective_permeability_precision for r in results
        ),
        min_immune_discrimination_f1=min(r.min_immune_discrimination_f1 for r in results),
        mean_baseline_poly_mesh_health=round(
            sum(r.baseline_poly_mesh_health for r in results) / n, 4
        ),
        mean_governed_poly_mesh_health=round(
            sum(r.governed_poly_mesh_health for r in results) / n, 4
        ),
        mean_poly_mesh_lift=round(sum(r.poly_mesh_lift for r in results) / n, 4),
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
    print(json.dumps(asdict(run_architects_block100_benchmark()), indent=2))
