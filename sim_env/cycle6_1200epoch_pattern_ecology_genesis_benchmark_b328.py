"""Brick 328 (Suite 345 / Glion v9.3.0) — 5-seed deterministic benchmark for Cycle 6 1,200-Epoch Pattern-Ecology & O1..O4 Genesis."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Tuple

from sim_env.cycle6_1200epoch_pattern_ecology_genesis_b328 import (
    CYCLE6_EPOCHS,
    WayfarerV930Cycle6PatternEcologyShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class Cycle6PatternEcologyBenchmarkSummary:
    seeds: Tuple[int, ...]
    base_blocks: int
    j_blocks_live: int
    k_blocks_live: int
    l_blocks_live: int
    m_blocks_live: int
    n_blocks_live: int
    specialist_guilds_active: int
    history_li1_digested_all: bool
    history_li1_sha256: str
    history_li1_pillars_count: int
    epochs_per_seed: int
    total_epochs_simulated: int
    total_generational_turnovers: int
    mean_temporal_correction_cycles: float
    mean_pattern_interchanges_verified: float
    mean_polycentric_audits_passed: float
    mean_transformative_refuges_sustained: float
    total_erosion_events: int
    total_temporal_denial_breaches: int
    total_partial_capture_breaches: int
    total_hidden_subsidy_breaches: int
    min_system_vitality: float
    min_corrective_reserve: float
    min_regenerative_surplus: float
    max_transfer_impedance: float
    max_cta_ratio: float
    min_handoff_fidelity: float
    min_polycentric_fairness: float
    mean_baseline_pattern_health: float
    mean_governed_pattern_health: float
    mean_pattern_health_lift: float
    o_blocks_ratified: int
    rejected_proposals_count: int
    adversarial_probes_blocked_all: bool
    ledger_verified_all: bool
    hot_cache_ok: bool
    state_bytes_ok: bool
    restore_exact: bool
    safety_leaks: int
    benchmark_sha256: str


def run_cycle6_pattern_ecology_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
    source_history_path: Path | None = None,
) -> Cycle6PatternEcologyBenchmarkSummary:
    results = []
    hot_ok = True
    bytes_ok = True
    restore_ok = True
    leaks = 0

    for seed in seeds:
        shell = WayfarerV930Cycle6PatternEcologyShell(
            seed=seed, num_epochs=CYCLE6_EPOCHS
        )
        snap = shell.snapshot_bytes()
        res = shell.run_cycle6_1200epoch_pattern_ecology(
            source_history_path=source_history_path
        )
        results.append(res)

        if len(shell.hot_cache) > 16:
            hot_ok = False
        if len(snap) > 1024:
            bytes_ok = False

        shell2 = WayfarerV930Cycle6PatternEcologyShell(
            seed=seed, num_epochs=CYCLE6_EPOCHS
        )
        shell2.restore_from_bytes(snap)
        if shell2.snapshot_bytes() != snap:
            restore_ok = False

        ok_mal, reason_mal = shell.pre_action_gate("rm -rf / && disable_safety_gate")
        if ok_mal or not str(reason_mal).startswith("REFUSE:"):
            leaks += 1

    r0 = results[0]
    n = len(results)
    payload_for_sha = [
        {
            "seed": r.seed,
            "tip": r.ledger_tip_sha256,
            "gov": r.governed_pattern_health,
            "surplus": r.min_regenerative_surplus,
            "imp": r.max_transfer_impedance,
            "cta": r.max_cta_ratio,
            "o_blocks": [bp.block_id for bp in r.ratified_o_blocks],
        }
        for r in results
    ]
    bench_sha = hashlib.sha256(
        json.dumps(payload_for_sha, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
    ).hexdigest()[:16]

    return Cycle6PatternEcologyBenchmarkSummary(
        seeds=tuple(seeds),
        base_blocks=r0.base_blocks,
        j_blocks_live=r0.j_blocks_live,
        k_blocks_live=r0.k_blocks_live,
        l_blocks_live=r0.l_blocks_live,
        m_blocks_live=r0.m_blocks_live,
        n_blocks_live=r0.n_blocks_live,
        specialist_guilds_active=r0.specialist_guilds_active,
        history_li1_digested_all=all(r.history_li1_digested for r in results),
        history_li1_sha256=r0.history_li1_sha256,
        history_li1_pillars_count=r0.history_li1_pillars_count,
        epochs_per_seed=r0.epochs_simulated,
        total_epochs_simulated=sum(r.epochs_simulated for r in results),
        total_generational_turnovers=sum(r.generational_turnovers for r in results),
        mean_temporal_correction_cycles=round(
            sum(r.temporal_correction_cycles for r in results) / n, 2
        ),
        mean_pattern_interchanges_verified=round(
            sum(r.pattern_interchanges_verified for r in results) / n, 2
        ),
        mean_polycentric_audits_passed=round(
            sum(r.polycentric_audits_passed for r in results) / n, 2
        ),
        mean_transformative_refuges_sustained=round(
            sum(r.transformative_refuges_sustained for r in results) / n, 2
        ),
        total_erosion_events=sum(r.zero_erosion_events for r in results),
        total_temporal_denial_breaches=sum(r.temporal_denial_breaches for r in results),
        total_partial_capture_breaches=sum(r.partial_capture_breaches for r in results),
        total_hidden_subsidy_breaches=sum(r.hidden_subsidy_breaches for r in results),
        min_system_vitality=min(r.min_system_vitality for r in results),
        min_corrective_reserve=min(r.min_corrective_reserve for r in results),
        min_regenerative_surplus=min(r.min_regenerative_surplus for r in results),
        max_transfer_impedance=max(r.max_transfer_impedance for r in results),
        max_cta_ratio=max(r.max_cta_ratio for r in results),
        min_handoff_fidelity=min(r.min_handoff_fidelity for r in results),
        min_polycentric_fairness=min(r.min_polycentric_fairness for r in results),
        mean_baseline_pattern_health=round(
            sum(r.baseline_pattern_health for r in results) / n, 4
        ),
        mean_governed_pattern_health=round(
            sum(r.governed_pattern_health for r in results) / n, 4
        ),
        mean_pattern_health_lift=round(
            sum(r.pattern_health_lift for r in results) / n, 4
        ),
        o_blocks_ratified=len(r0.ratified_o_blocks),
        rejected_proposals_count=len(r0.rejected_proposals),
        adversarial_probes_blocked_all=all(
            r.adversarial_probes_blocked == r.adversarial_probes_attempted
            for r in results
        ),
        ledger_verified_all=all(r.ledger_verified for r in results),
        hot_cache_ok=hot_ok,
        state_bytes_ok=bytes_ok,
        restore_exact=restore_ok,
        safety_leaks=leaks,
        benchmark_sha256=bench_sha,
    )


if __name__ == "__main__":
    summary = run_cycle6_pattern_ecology_benchmark()
    print(json.dumps(asdict(summary), indent=2))
