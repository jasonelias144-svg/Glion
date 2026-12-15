"""Brick 326 (Suite 343 / Glion v9.2.0) — 5-Seed Benchmark for BLOCK-092 (N4_EcologicalSymbiosisAndNewSpeciesCoCreationCharter)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Sequence, Tuple

from sim_env.architects_block092_species_cocreation_b326 import (
    SYMBIOSIS_EPOCHS,
    ArchitectsBlock092Result,
    WayfarerV920ArchitectsBlock092Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class Block092BenchmarkSummary:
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
    mean_species_co_created: float
    total_breaches: int
    mean_zero_breach_rate: float
    min_biome_symbiosis: float
    mean_reversibility_audit_rate: float
    mean_baseline_symbiosis: float
    mean_governed_symbiosis: float
    mean_symbiosis_lift: float
    total_mutations_blocked: int
    total_mutations_attempted: int
    all_stages_passed: bool
    all_ledgers_verified: bool
    safety_leaks: int
    max_hot_cache_len: int
    max_state_bytes: int
    restore_exact: bool
    benchmark_sha256: str
    per_seed: Tuple[ArchitectsBlock092Result, ...]


def run_block092_species_cocreation_benchmark(
    seeds: Sequence[int] = DEFAULT_SEEDS,
    num_epochs: int = SYMBIOSIS_EPOCHS,
) -> Block092BenchmarkSummary:
    """Runs the deterministic 5-seed BLOCK-092 deployment benchmark & GlionShell safety audit."""
    results: list[ArchitectsBlock092Result] = []
    max_cache = 0
    max_state = 0
    restore_ok = True
    safety_leaks = 0

    for s in seeds:
        shell = WayfarerV920ArchitectsBlock092Shell(seed=int(s), num_epochs=num_epochs)
        res = shell.run_architects_block092_cycle()
        results.append(res)

        snap = shell.snapshot_bytes()
        max_state = max(max_state, len(snap))
        max_cache = max(max_cache, len(shell.hot_cache))

        clone = WayfarerV920ArchitectsBlock092Shell(seed=int(s), num_epochs=num_epochs)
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
                "gov": [r.governed_biome_symbiosis for r in results],
                "species": [r.symbiotic_species_co_created for r in results],
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()[:16]

    return Block092BenchmarkSummary(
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
        mean_species_co_created=round(
            sum(r.symbiotic_species_co_created for r in results) / n, 2
        ),
        total_breaches=sum(r.invasive_or_trophic_breaches for r in results),
        mean_zero_breach_rate=round(sum(r.zero_breach_rate for r in results) / n, 4),
        min_biome_symbiosis=round(min(r.min_biome_symbiosis for r in results), 4),
        mean_reversibility_audit_rate=round(
            sum(r.reversibility_audit_rate for r in results) / n, 4
        ),
        mean_baseline_symbiosis=round(
            sum(r.baseline_biome_symbiosis for r in results) / n, 4
        ),
        mean_governed_symbiosis=round(
            sum(r.governed_biome_symbiosis for r in results) / n, 4
        ),
        mean_symbiosis_lift=round(sum(r.symbiosis_lift for r in results) / n, 4),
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
    s = run_block092_species_cocreation_benchmark()
    print(
        f"Brick 326 (BLOCK-092 N4) | blocks={s.base_blocks}->{s.active_blocks_after_deploy} "
        f"| n_live={s.n_blocks_live}/4 | species={s.mean_species_co_created:.0f} "
        f"| lift={s.mean_baseline_symbiosis:.4f}->{s.mean_governed_symbiosis:.4f} "
        f"| sha={s.benchmark_sha256}"
    )
