"""Suite 353 (Brick 336 / Glion v9.4.0) clean-room verifier for BLOCK-098 (P2) live deployment."""

from __future__ import annotations

import json
import sys

from sim_env.architects_block098_kaggle48h_polyrhythm_benchmark_b336 import (
    DEFAULT_SEEDS,
    run_architects_block098_benchmark,
)


def main() -> int:
    summary = run_architects_block098_benchmark(seeds=DEFAULT_SEEDS)
    repeat = run_architects_block098_benchmark(seeds=DEFAULT_SEEDS)
    deterministic = summary.benchmark_sha256 == repeat.benchmark_sha256

    gates = {
        "G1_cycle7_charter_runner_and_wal_sqlite_verified": (
            summary.charter_verified_all
            and summary.kaggle_runner_verified_all
            and summary.wal_sqlite_resume_exact_all
            and summary.max_crash_resume_drift == 0.0
        ),
        "G2_live_registry_upgraded_97_to_98_p2": (
            summary.base_blocks == 97
            and summary.active_blocks_after_deploy == 98
            and summary.p_blocks_live == 2
            and summary.specialist_guilds_active == 8
            and summary.unilateral_legislative_power is False
        ),
        "G3_48h_576bin_coverage_and_zero_breaches": (
            summary.total_bins_simulated == 2880
            and summary.total_checkpoints_written == 240
            and summary.total_breaches == 0
        ),
        "G4_polyrhythm_coherence_rest_and_lift_floors": (
            summary.min_polyrhythm_coherence >= 0.96
            and summary.max_fast_clock_dominance <= 0.25
            and summary.min_protected_rest_share >= 0.16
            and summary.mean_endurance_health_lift >= 0.25
        ),
        "G5_red_team_tempo_mutations_blocked": summary.mutations_blocked_all,
        "G6_crypto_ledger_and_determinism": (
            summary.ledger_verified_all and deterministic
        ),
        "G7_glion_shell_safety_and_restore_invariants": (
            summary.hot_cache_ok
            and summary.state_bytes_ok
            and summary.restore_exact
            and summary.safety_leaks == 0
        ),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print(f"=== SUITE 353 (BRICK 336 / BLOCK-098 P2) VERIFICATION: {passed}/{total} GATES ===")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        json.dumps(
            {
                "block_id": summary.block_id,
                "block_code": summary.block_code,
                "active_blocks_after_deploy": summary.active_blocks_after_deploy,
                "p_blocks_live": summary.p_blocks_live,
                "upgraded_registry_sha256": summary.upgraded_registry_sha256,
                "total_bins_simulated": summary.total_bins_simulated,
                "total_checkpoints_written": summary.total_checkpoints_written,
                "max_crash_resume_drift": summary.max_crash_resume_drift,
                "min_protected_rest_share": summary.min_protected_rest_share,
                "min_polyrhythm_coherence": summary.min_polyrhythm_coherence,
                "max_fast_clock_dominance": summary.max_fast_clock_dominance,
                "mean_baseline_endurance_health": summary.mean_baseline_endurance_health,
                "mean_governed_endurance_health": summary.mean_governed_endurance_health,
                "mean_endurance_health_lift": summary.mean_endurance_health_lift,
                "benchmark_sha256": summary.benchmark_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
