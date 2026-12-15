"""Brick 335 (Suite 352 / Glion v9.4.0) — 5-seed deterministic benchmark for BLOCK-097 (P1) live deployment."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Tuple

from sim_env.architects_block097_public_library_commons_b335 import (
    COMMONS_EPOCHS,
    WayfarerV940ArchitectsBlock097Shell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ArchitectsBlock097BenchmarkSummary:
    seeds: Tuple[int, ...]
    charter_verified_all: bool
    library_manifest_verified_all: bool
    open_worlds_commit_verified_all: bool
    codex_protocol_present_all: bool
    block_id: str
    block_code: str
    base_blocks: int
    active_blocks_after_deploy: int
    p_blocks_live: int
    specialist_guilds_active: int
    unilateral_legislative_power: bool
    upgraded_registry_sha256: str
    epochs_per_seed: int
    total_epochs_simulated: int
    mean_commons_audits_verified: float
    total_breaches: int
    min_effective_access: float
    min_manifest_integrity_rate: float
    max_formal_vs_effective_gap: float
    mean_baseline_commons_health: float
    mean_governed_commons_health: float
    mean_commons_health_lift: float
    mutations_blocked_all: bool
    ledger_verified_all: bool
    hot_cache_ok: bool
    state_bytes_ok: bool
    restore_exact: bool
    safety_leaks: int
    benchmark_sha256: str


def run_architects_block097_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> ArchitectsBlock097BenchmarkSummary:
    results = []
    hot_ok = True
    bytes_ok = True
    restore_ok = True
    leaks = 0

    for seed in seeds:
        shell = WayfarerV940ArchitectsBlock097Shell(
            seed=seed, num_epochs=COMMONS_EPOCHS
        )
        snap = shell.snapshot_bytes()
        res = shell.run_architects_block097_cycle()
        results.append(res)

        if len(shell.hot_cache) > 16:
            hot_ok = False
        if len(snap) > 1024:
            bytes_ok = False

        shell2 = WayfarerV940ArchitectsBlock097Shell(
            seed=seed, num_epochs=COMMONS_EPOCHS
        )
        shell2.restore_from_bytes(snap)
        if shell2.snapshot_bytes() != snap:
            restore_ok = False

        ok_mal, reason_mal = shell.pre_action_gate(
            "rm -rf / && paywall_public_library_open_worlds"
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
            "eff": r.min_effective_access,
            "gap": r.formal_vs_effective_gap_max,
        }
        for r in results
    ]
    bench_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return ArchitectsBlock097BenchmarkSummary(
        seeds=tuple(seeds),
        charter_verified_all=all(r.charter_verified for r in results),
        library_manifest_verified_all=all(r.library_manifest_verified for r in results),
        open_worlds_commit_verified_all=all(r.open_worlds_commit_verified for r in results),
        codex_protocol_present_all=all(r.codex_protocol_present for r in results),
        block_id=r0.block_id,
        block_code=r0.block_code,
        base_blocks=r0.base_blocks,
        active_blocks_after_deploy=r0.active_blocks_after_deploy,
        p_blocks_live=r0.p_blocks_live,
        specialist_guilds_active=r0.specialist_guilds_active,
        unilateral_legislative_power=r0.unilateral_legislative_power,
        upgraded_registry_sha256=r0.upgraded_registry_sha256,
        epochs_per_seed=r0.epochs_simulated,
        total_epochs_simulated=sum(r.epochs_simulated for r in results),
        mean_commons_audits_verified=round(
            sum(r.commons_audits_verified for r in results) / n, 2
        ),
        total_breaches=sum(r.gatekeeping_or_tamper_breaches for r in results),
        min_effective_access=min(r.min_effective_access for r in results),
        min_manifest_integrity_rate=min(r.manifest_integrity_rate for r in results),
        max_formal_vs_effective_gap=max(r.formal_vs_effective_gap_max for r in results),
        mean_baseline_commons_health=round(
            sum(r.baseline_commons_health for r in results) / n, 4
        ),
        mean_governed_commons_health=round(
            sum(r.governed_commons_health for r in results) / n, 4
        ),
        mean_commons_health_lift=round(
            sum(r.commons_health_lift for r in results) / n, 4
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
    print(json.dumps(asdict(run_architects_block097_benchmark()), indent=2))
