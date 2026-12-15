"""Suite 349 (Brick 332 / Glion v9.3.0) clean-room verifier for BLOCK-096 (O4) live deployment."""

from __future__ import annotations

import json
import sys

from sim_env.architects_block096_metabolic_refuge_net_benchmark_b332 import (
    DEFAULT_SEEDS,
    run_architects_block096_benchmark,
)


def main() -> int:
    summary = run_architects_block096_benchmark(seeds=DEFAULT_SEEDS)
    repeat = run_architects_block096_benchmark(seeds=DEFAULT_SEEDS)
    deterministic = summary.benchmark_sha256 == repeat.benchmark_sha256

    gates = {
        "G1_cycle6_charter_verified_for_block096": summary.charter_verified_all,
        "G2_live_registry_upgraded_95_to_96_o4": (
            summary.base_blocks == 95
            and summary.active_blocks_after_deploy == 96
            and summary.o_blocks_live == 4
            and summary.specialist_guilds_active == 8
        ),
        "G3_zero_hidden_subsidy_or_capture_breaches": (
            summary.total_epochs_simulated == 400 and summary.total_breaches == 0
        ),
        "G4_surplus_refuge_and_audit_floors": (
            summary.min_regenerative_surplus >= 0.22
            and summary.min_refuge_integrity >= 0.96
            and summary.min_hidden_subsidy_audit_rate == 1.0
            and summary.mean_metabolic_lift >= 0.50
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
    print(f"=== SUITE 349 (BRICK 332 / BLOCK-096 O4) VERIFICATION: {passed}/{total} GATES ===")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        json.dumps(
            {
                "block_id": summary.block_id,
                "active_blocks_after_deploy": summary.active_blocks_after_deploy,
                "o_blocks_live": summary.o_blocks_live,
                "upgraded_registry_sha256": summary.upgraded_registry_sha256,
                "mean_refuges_sustained": summary.mean_refuges_sustained,
                "min_regenerative_surplus": summary.min_regenerative_surplus,
                "min_refuge_integrity": summary.min_refuge_integrity,
                "min_hidden_subsidy_audit_rate": summary.min_hidden_subsidy_audit_rate,
                "mean_baseline_metabolic_health": summary.mean_baseline_metabolic_health,
                "mean_governed_metabolic_health": summary.mean_governed_metabolic_health,
                "mean_metabolic_lift": summary.mean_metabolic_lift,
                "benchmark_sha256": summary.benchmark_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
