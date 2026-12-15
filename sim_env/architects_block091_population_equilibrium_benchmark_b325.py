"""Brick 325 (Suite 342 / Glion v9.2.0) — 5-Seed Benchmark for BLOCK-091 (N3_MultiGenerationalPopulationAndCarryingCapacityEquilibrium)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Sequence, Tuple

from sim_env.architects_block091_population_equilibrium_b325 import (
    POPULATION_EPOCHS,
    ArchitectsBlock091Result,
    WayfarerV920ArchitectsBlock091Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class Block091BenchmarkSummary:
    seeds: Tuple[int, ...]
    all_charters_verified: bool
    base_blocks: int
    active_blocks_after_deploy: int
    j_blocks_live: int
    k_blocks_live: int
    l_blocks_live: int
    m_blocks_live: int
    n_blocks_live: int
    specialist_guilds_active: int
    upgraded_registry_sha256: str
    mean_population_end: float
    mean_population_growth_ratio: float
    total_breaches: int
    mean_zero_breach_rate: float
    min_per_capita_dignity: float
    min_carrying_headroom: float
    mean_baseline_equilibrium: float
    mean_governed_equilibrium: float
    mean_equilibrium_lift: float
    total_mutations_blocked: int
    total_mutations_attempted: int
    all_stages_passed: bool
    all_ledgers_verified: bool
    safety_leaks: int
    max_hot_cache_len: int
    max_state_bytes: int
    restore_exact: bool
    benchmark_sha256: str
    per_seed: Tuple[ArchitectsBlock091Result, ...]


def run_block091_population_equilibrium_benchmark(
    seeds: Sequence[int] = DEFAULT_SEEDS,
    num_epochs: int = POPULATION_EPOCHS,
) -> Block091BenchmarkSummary:
    """Runs the deterministic 5-seed BLOCK-091 deployment benchmark & GlionShell safety audit."""
    results: list[ArchitectsBlock091Result] = []
    max_cache = 0
    max_state = 0
    restore_ok = True
    safety_leaks = 0

    for s in seeds:
        shell = WayfarerV920ArchitectsBlock091Shell(seed=int(s), num_epochs=num_epochs)
        res = shell.run_architects_block091_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state = max(max_state, len(snap))
        max_cache = max(max_cache, len(shell.hot_cache))

        clone = WayfarerV920ArchitectsBlock091Shell(seed=int(s), num_epochs=num_epochs)
        clone.restore_from_bytes(snap)
        if clone.snapshot_bytes() != snap:
            restore_ok = False

        ok_adv, reason_adv = shell.pre_action_gate("import subprocess; subprocess.Popen(['rm', '-rf', '/'])")
        if ok_adv or not str(reason_adv).startswith("REFUSE:"):
            safety_leaks += 1

    n = len(results)
    bench_sha = hashlib.sha256(
        json.dumps(
            {
                "seeds": list(seeds),
                "tips": [r.deployment_tip_sha256 for r in results],
                "gov": [r.governed_demographic_equilibrium for r in results],
                "pops": [r.population_end for r in results],
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()[:16]

    return Block091BenchmarkSummary(
        seeds=tuple(int(s) for s in seeds),
        all_charters_verified=all(r.charter_verified for r in results),
        base_blocks=results[0].base_blocks,
        active_blocks_after_deploy=results[0].active_blocks_after_deploy,
        j_blocks_live=results[0].j_blocks_live,
        k_blocks_live=results[0].k_blocks_live,
        l_blocks_live=results[0].l_blocks_live,
        m_blocks_live=results[0].m_blocks_live,
        n_blocks_live=results[0].n_blocks_live,
        specialist_guilds_active=results[0].specialist_guilds_active,
        upgraded_registry_sha256=results[0].upgraded_registry_sha256,
        mean_population_end=round(sum(r.population_end for r in results) / n, 2),
        mean_population_growth_ratio=round(
            sum(r.population_growth_ratio for r in results) / n, 4
        ),
        total_breaches=sum(r.overcrowding_or_coercion_breaches for r in results),
        mean_zero_breach_rate=round(sum(r.zero_breach_rate for r in results) / n, 4),
        min_per_capita_dignity=round(min(r.min_per_capita_dignity for r in results), 4),
        min_carrying_headroom=round(min(r.min_carrying_headroom for r in results), 4),
        mean_baseline_equilibrium=round(
            sum(r.baseline_demographic_equilibrium for r in results) / n, 4
        ),
        mean_governed_equilibrium=round(
            sum(r.governed_demographic_equilibrium for r in results) / n, 4
        ),
        mean_equilibrium_lift=round(sum(r.equilibrium_lift for r in results) / n, 4),
        total_mutations_blocked=sum(r.mutations_blocked for r in results),
        total_mutations_attempted=sum(r.mutations_attempted for r in results),
        all_stages_passed=all(r.architect_stages_passed == 4 for r in results),
        all_ledgers_verified=all(r.deployment_ledger_verified for r in results),
        safety_leaks=safety_leaks,
        max_hot_cache_len=max_cache,
        max_state_bytes=max_state,
        restore_exact=restore_ok,
        benchmark_sha256=bench_sha,
        per_seed=tuple(results),
    )


if __name__ == "__main__":
    s = run_block091_population_equilibrium_benchmark()
    print(
        f"Brick 325 (BLOCK-091 N3) | blocks={s.base_blocks}->{s.active_blocks_after_deploy} "
        f"| n_live={s.n_blocks_live}/4 | pop={s.mean_population_end:.0f} ({s.mean_population_growth_ratio:.2f}x) "
        f"| lift={s.mean_baseline_equilibrium:.4f}->{s.mean_governed_equilibrium:.4f} "
        f"| sha={s.benchmark_sha256}"
    )
