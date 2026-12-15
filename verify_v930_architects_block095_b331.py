"""Suite 348 (Brick 331 / Glion v9.3.0) clean-room verifier for BLOCK-095 (O3) live deployment."""

from __future__ import annotations

import json
import sys

from sim_env.architects_block095_polycentric_wholehood_benchmark_b331 import (
    DEFAULT_SEEDS,
    run_architects_block095_benchmark,
)


def main() -> int:
    summary = run_architects_block095_benchmark(seeds=DEFAULT_SEEDS)
    repeat = run_architects_block095_benchmark(seeds=DEFAULT_SEEDS)
    deterministic = summary.benchmark_sha256 == repeat.benchmark_sha256

    gates = {
        "G1_cycle6_charter_verified_for_block095": summary.charter_verified_all,
        "G2_live_registry_upgraded_94_to_95_o3": (
            summary.base_blocks == 94
            and summary.active_blocks_after_deploy == 95
            and summary.o_blocks_live == 3
            and summary.specialist_guilds_active == 8
        ),
        "G3_zero_partial_to_sovereign_breaches": (
            summary.total_epochs_simulated == 375 and summary.total_breaches == 0
        ),
        "G4_polycentric_non_absorption_and_ultimacy_floors": (
            summary.min_polycentric_fairness >= 0.96
            and summary.min_non_absorption_index >= 0.96
            and summary.min_ultimacy_audit_rate == 1.0
            and summary.mean_stewardship_lift >= 0.50
        ),
        "G5_red_team_sabotage_mutations_blocked": summary.mutations_blocked_all,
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
    print(f"=== SUITE 348 (BRICK 331 / BLOCK-095 O3) VERIFICATION: {passed}/{total} GATES ===")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        json.dumps(
            {
                "block_id": summary.block_id,
                "active_blocks_after_deploy": summary.active_blocks_after_deploy,
                "o_blocks_live": summary.o_blocks_live,
                "upgraded_registry_sha256": summary.upgraded_registry_sha256,
                "mean_polycentric_audits_verified": summary.mean_polycentric_audits_verified,
                "min_polycentric_fairness": summary.min_polycentric_fairness,
                "min_non_absorption_index": summary.min_non_absorption_index,
                "min_ultimacy_audit_rate": summary.min_ultimacy_audit_rate,
                "mean_baseline_stewardship_health": summary.mean_baseline_stewardship_health,
                "mean_governed_stewardship_health": summary.mean_governed_stewardship_health,
                "mean_stewardship_lift": summary.mean_stewardship_lift,
                "benchmark_sha256": summary.benchmark_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
