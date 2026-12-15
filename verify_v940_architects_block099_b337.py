"""Suite 354 (Brick 337 / Glion v9.4.0) clean-room verifier for BLOCK-099 (P3) live deployment."""

from __future__ import annotations

import json
import sys

from sim_env.architects_block099_ocean_telemetry_bridge_benchmark_b337 import (
    DEFAULT_SEEDS,
    run_architects_block099_benchmark,
)


def main() -> int:
    summary = run_architects_block099_benchmark(seeds=DEFAULT_SEEDS)
    repeat = run_architects_block099_benchmark(seeds=DEFAULT_SEEDS)
    deterministic = summary.benchmark_sha256 == repeat.benchmark_sha256

    gates = {
        "G1_cycle7_charter_and_elected_atlas_n3_n4_verified": (
            summary.charter_verified_all
            and summary.atlas_n3_n4_verified_all
            and summary.direct_neighbors_verified_all
            and summary.primary_node == "N3"
            and summary.relay_node == "N4"
            and summary.vertical_strata_count == 5
        ),
        "G2_live_registry_upgraded_98_to_99_p3": (
            summary.base_blocks == 98
            and summary.active_blocks_after_deploy == 99
            and summary.p_blocks_live == 3
            and summary.specialist_guilds_active == 8
            and summary.unilateral_legislative_power is False
        ),
        "G3_zero_geo_coupling_or_telemetry_breaches": (
            summary.total_epochs_simulated == 400 and summary.total_breaches == 0
        ),
        "G4_fidelity_relay_sync_continuity_and_lift_floors": (
            summary.min_geo_coupling_fidelity >= 0.96
            and summary.min_n4_relay_sync >= 0.95
            and summary.max_telemetry_drift <= 0.03
            and summary.min_vertical_habitat_continuity == 1.0
            and summary.mean_coupling_health_lift >= 0.35
        ),
        "G5_red_team_geo_mutations_blocked": summary.mutations_blocked_all,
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
    print(f"=== SUITE 354 (BRICK 337 / BLOCK-099 P3) VERIFICATION: {passed}/{total} GATES ===")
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
                "network_id": summary.network_id,
                "primary_node": summary.primary_node,
                "primary_depth_m": summary.primary_depth_m,
                "relay_node": summary.relay_node,
                "relay_depth_m": summary.relay_depth_m,
                "total_epochs_simulated": summary.total_epochs_simulated,
                "min_geo_coupling_fidelity": summary.min_geo_coupling_fidelity,
                "min_n4_relay_sync": summary.min_n4_relay_sync,
                "max_telemetry_drift": summary.max_telemetry_drift,
                "min_vertical_habitat_continuity": summary.min_vertical_habitat_continuity,
                "mean_baseline_coupling_health": summary.mean_baseline_coupling_health,
                "mean_governed_coupling_health": summary.mean_governed_coupling_health,
                "mean_coupling_health_lift": summary.mean_coupling_health_lift,
                "benchmark_sha256": summary.benchmark_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
