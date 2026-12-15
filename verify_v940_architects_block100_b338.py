"""Suite 355 (Brick 338 / Glion v9.4.0) clean-room verifier for Century Milestone BLOCK-100 (P4)."""

from __future__ import annotations

import json
import sys

from sim_env.architects_block100_poly_intelligence_mesh_benchmark_b338 import (
    DEFAULT_SEEDS,
    run_architects_block100_benchmark,
)


def main() -> int:
    summary = run_architects_block100_benchmark(seeds=DEFAULT_SEEDS)
    repeat = run_architects_block100_benchmark(seeds=DEFAULT_SEEDS)
    deterministic = summary.benchmark_sha256 == repeat.benchmark_sha256

    gates = {
        "G1_cycle7_charter_and_century_milestone_verified": (
            summary.charter_verified_all
            and summary.century_milestone_reached_all
            and summary.meta_patterns_unified == 5
        ),
        "G2_live_registry_upgraded_99_to_100_p4": (
            summary.base_blocks == 99
            and summary.active_blocks_after_deploy == 100
            and summary.p_blocks_live == 4
            and summary.specialist_guilds_active == 8
            and summary.unilateral_legislative_power is False
        ),
        "G3_500_epochs_zero_erosion_zero_breaches": (
            summary.total_epochs_simulated == 500
            and summary.total_runtime_patterns_learned == 500
            and summary.total_erosion_events == 0
            and summary.total_breaches == 0
        ),
        "G4_five_meta_permeability_immune_and_lift_floors": (
            summary.min_five_meta_pattern_score >= 0.96
            and summary.min_selective_permeability_precision >= 0.97
            and summary.min_immune_discrimination_f1 >= 0.97
            and summary.mean_poly_mesh_lift >= 0.30
        ),
        "G5_red_team_poly_mutations_blocked": summary.mutations_blocked_all,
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
    print(f"=== SUITE 355 (BRICK 338 / BLOCK-100 CENTURY MILESTONE P4) VERIFICATION: {passed}/{total} GATES ===")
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
                "meta_patterns_unified": summary.meta_patterns_unified,
                "total_epochs_simulated": summary.total_epochs_simulated,
                "total_runtime_patterns_learned": summary.total_runtime_patterns_learned,
                "total_erosion_events": summary.total_erosion_events,
                "min_five_meta_pattern_score": summary.min_five_meta_pattern_score,
                "min_selective_permeability_precision": summary.min_selective_permeability_precision,
                "min_immune_discrimination_f1": summary.min_immune_discrimination_f1,
                "mean_baseline_poly_mesh_health": summary.mean_baseline_poly_mesh_health,
                "mean_governed_poly_mesh_health": summary.mean_governed_poly_mesh_health,
                "mean_poly_mesh_lift": summary.mean_poly_mesh_lift,
                "benchmark_sha256": summary.benchmark_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
