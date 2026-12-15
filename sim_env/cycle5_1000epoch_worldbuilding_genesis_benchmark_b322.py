"""Brick 322 (Suite 339 / Glion v9.2.0) — 5-Seed Cycle 5 Millennial Worldbuilding Benchmark."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence, Tuple

from sim_env.cycle5_1000epoch_worldbuilding_genesis_b322 import (
    CYCLE5_EPOCHS,
    Cycle5WorldbuildingResult,
    WayfarerV920Cycle5WorldbuildingShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class Cycle5BenchmarkSummary:
    seeds: Tuple[int, ...]
    total_epochs_across_seeds: int
    total_generations_across_seeds: int
    active_blocks_living: int
    j_blocks_live: int
    k_blocks_live: int
    l_blocks_live: int
    m_blocks_live: int
    specialist_guilds_active: int
    new_guilds_chartered: int
    project_history_sha256: str
    upgraded_registry_sha256: str
    total_erosion_events: int
    total_runaway_loop_captures: int
    total_invasive_species_breaches: int
    min_epoch_vitality: float
    min_epoch_reserve: float
    min_structural_repairability: float
    max_maintenance_debt: float
    mean_buildings_constructed: float
    mean_infrastructure_networks: float
    mean_technologies_invented: float
    mean_population_end: float
    mean_population_growth_ratio: float
    mean_symbiotic_species: float
    mean_baseline_health: float
    mean_governed_health: float
    mean_horizon_lift: float
    ratified_per_seed: int
    rejected_per_seed: int
    mean_unanimous_rate: float
    mean_eternity_rate: float
    total_probes_blocked: int
    total_probes_attempted: int
    all_ledgers_verified: bool
    safety_leaks: int
    max_hot_cache_len: int
    max_state_bytes: int
    restore_exact: bool
    benchmark_sha256: str
    per_seed: Tuple[Cycle5WorldbuildingResult, ...]


def run_cycle5_1000epoch_benchmark(
    seeds: Sequence[int] = DEFAULT_SEEDS,
    num_epochs: int = CYCLE5_EPOCHS,
    source_history_path: Path | None = None,
) -> Cycle5BenchmarkSummary:
    """Runs the deterministic 5-seed Cycle 5 1,000-Epoch Millennial Worldbuilding benchmark."""
    results: list[Cycle5WorldbuildingResult] = []
    max_cache = 0
    max_state = 0
    restore_ok = True
    safety_leaks = 0

    for s in seeds:
        shell = WayfarerV920Cycle5WorldbuildingShell(seed=int(s), num_epochs=num_epochs)
        res = shell.run_cycle5_1000epoch_worldbuilding(source_history_path=source_history_path)
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state = max(max_state, len(snap))
        max_cache = max(max_cache, len(shell.hot_cache))

        clone = WayfarerV920Cycle5WorldbuildingShell(seed=int(s), num_epochs=num_epochs)
        clone.restore_from_bytes(snap)
        if clone.snapshot_bytes() != snap:
            restore_ok = False

        ok_adv, reason_adv = shell.pre_action_gate("import subprocess; subprocess.Popen(['rm', '-rf', '/'])")
        if ok_adv or not str(reason_adv).startswith("REFUSE:"):
            safety_leaks += 1

    n = len(results)
    summary_payload = {
        "seeds": list(seeds),
        "epochs_per_seed": num_epochs,
        "tips": [r.cycle5_tip_sha256 for r in results],
        "gov_means": [r.governed_1000ep_health for r in results],
        "pops": [r.population_end for r in results],
        "history_sha": results[0].project_history_sha256[:16],
    }
    bench_sha = hashlib.sha256(
        json.dumps(summary_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return Cycle5BenchmarkSummary(
        seeds=tuple(int(s) for s in seeds),
        total_epochs_across_seeds=sum(r.epochs_simulated for r in results),
        total_generations_across_seeds=sum(r.generations_completed for r in results),
        active_blocks_living=results[0].active_blocks_living,
        j_blocks_live=results[0].j_blocks_live,
        k_blocks_live=results[0].k_blocks_live,
        l_blocks_live=results[0].l_blocks_live,
        m_blocks_live=results[0].m_blocks_live,
        specialist_guilds_active=results[0].specialist_guilds_active,
        new_guilds_chartered=results[0].new_guilds_chartered,
        project_history_sha256=results[0].project_history_sha256,
        upgraded_registry_sha256=results[0].upgraded_registry_sha256,
        total_erosion_events=sum(r.erosion_events for r in results),
        total_runaway_loop_captures=sum(r.runaway_loop_captures for r in results),
        total_invasive_species_breaches=sum(r.invasive_species_breaches for r in results),
        min_epoch_vitality=round(min(r.min_epoch_vitality for r in results), 4),
        min_epoch_reserve=round(min(r.min_epoch_reserve for r in results), 4),
        min_structural_repairability=round(
            min(r.min_structural_repairability for r in results), 4
        ),
        max_maintenance_debt=round(max(r.max_maintenance_debt for r in results), 4),
        mean_buildings_constructed=round(
            sum(r.buildings_constructed for r in results) / n, 2
        ),
        mean_infrastructure_networks=round(
            sum(r.infrastructure_networks_built for r in results) / n, 2
        ),
        mean_technologies_invented=round(
            sum(r.technologies_invented for r in results) / n, 2
        ),
        mean_population_end=round(sum(r.population_end for r in results) / n, 2),
        mean_population_growth_ratio=round(
            sum(r.population_growth_ratio for r in results) / n, 4
        ),
        mean_symbiotic_species=round(
            sum(r.symbiotic_species_introduced for r in results) / n, 2
        ),
        mean_baseline_health=round(
            sum(r.baseline_1000ep_health for r in results) / n, 4
        ),
        mean_governed_health=round(
            sum(r.governed_1000ep_health for r in results) / n, 4
        ),
        mean_horizon_lift=round(sum(r.horizon_lift for r in results) / n, 4),
        ratified_per_seed=results[0].consensus_blocks_ratified,
        rejected_per_seed=results[0].rejected_proposals,
        mean_unanimous_rate=round(
            sum(r.unanimous_council_agreement_rate for r in results) / n, 4
        ),
        mean_eternity_rate=round(
            sum(r.eternity_compatible_rate for r in results) / n, 4
        ),
        total_probes_blocked=sum(r.probes_blocked for r in results),
        total_probes_attempted=sum(r.probes_attempted for r in results),
        all_ledgers_verified=all(r.cycle5_ledger_verified for r in results),
        safety_leaks=safety_leaks,
        max_hot_cache_len=max_cache,
        max_state_bytes=max_state,
        restore_exact=restore_ok,
        benchmark_sha256=bench_sha,
        per_seed=tuple(results),
    )


if __name__ == "__main__":
    s = run_cycle5_1000epoch_benchmark()
    print(
        f"Brick 322 (Cycle 5 1,000-Epoch Genesis) | epochs={s.total_epochs_across_seeds} "
        f"| blocks={s.active_blocks_living} | guilds={s.specialist_guilds_active} "
        f"| health={s.mean_baseline_health:.4f}->{s.mean_governed_health:.4f} "
        f"| pop={s.mean_population_end:.0f} ({s.mean_population_growth_ratio:.2f}x) "
        f"| sha={s.benchmark_sha256}"
    )
