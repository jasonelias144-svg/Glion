"""Suite 346 (Brick 329 / Glion v9.3.0) clean-room verifier for BLOCK-093 (O1) live deployment."""

from __future__ import annotations

import json
import sys

from sim_env.architects_block093_temporal_peace_mesh_benchmark_b329 import (
    DEFAULT_SEEDS,
    run_architects_block093_benchmark,
)


def main() -> int:
    summary = run_architects_block093_benchmark(seeds=DEFAULT_SEEDS)
    repeat = run_architects_block093_benchmark(seeds=DEFAULT_SEEDS)
    deterministic = summary.benchmark_sha256 == repeat.benchmark_sha256

    gates = {
        "G1_cycle6_charter_verified_for_block093": summary.charter_verified_all,
        "G2_live_registry_upgraded_92_to_93_o1": (
            summary.base_blocks == 92
            and summary.active_blocks_after_deploy == 93
            and summary.o_blocks_live == 1
            and summary.specialist_guilds_active == 8
        ),
        "G3_zero_temporal_denial_or_bridge_breaches": (
            summary.total_epochs_simulated == 325 and summary.total_breaches == 0
        ),
        "G4_reachability_cta_and_provenance_floors": (
            summary.min_corrective_reachability >= 0.96
            and summary.max_cta_ratio <= 0.65
            and summary.min_authority_provenance_rate == 1.0
            and summary.mean_peace_mesh_lift >= 0.50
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
    print(f"=== SUITE 346 (BRICK 329 / BLOCK-093 O1) VERIFICATION: {passed}/{total} GATES ===")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        json.dumps(
            {
                "block_id": summary.block_id,
                "active_blocks_after_deploy": summary.active_blocks_after_deploy,
                "o_blocks_live": summary.o_blocks_live,
                "upgraded_registry_sha256": summary.upgraded_registry_sha256,
                "mean_corrective_pathways_verified": summary.mean_corrective_pathways_verified,
                "min_corrective_reachability": summary.min_corrective_reachability,
                "max_cta_ratio": summary.max_cta_ratio,
                "min_authority_provenance_rate": summary.min_authority_provenance_rate,
                "mean_baseline_peace_mesh_health": summary.mean_baseline_peace_mesh_health,
                "mean_governed_peace_mesh_health": summary.mean_governed_peace_mesh_health,
                "mean_peace_mesh_lift": summary.mean_peace_mesh_lift,
                "benchmark_sha256": summary.benchmark_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
