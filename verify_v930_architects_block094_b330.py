"""Suite 347 (Brick 330 / Glion v9.3.0) clean-room verifier for BLOCK-094 (O2) live deployment."""

from __future__ import annotations

import json
import sys

from sim_env.architects_block094_pattern_handoff_grid_benchmark_b330 import (
    DEFAULT_SEEDS,
    run_architects_block094_benchmark,
)


def main() -> int:
    summary = run_architects_block094_benchmark(seeds=DEFAULT_SEEDS)
    repeat = run_architects_block094_benchmark(seeds=DEFAULT_SEEDS)
    deterministic = summary.benchmark_sha256 == repeat.benchmark_sha256

    gates = {
        "G1_cycle6_charter_verified_for_block094": summary.charter_verified_all,
        "G2_live_registry_upgraded_93_to_94_o2": (
            summary.base_blocks == 93
            and summary.active_blocks_after_deploy == 94
            and summary.o_blocks_live == 2
            and summary.specialist_guilds_active == 8
        ),
        "G3_zero_scale_capture_or_monopoly_breaches": (
            summary.total_epochs_simulated == 350 and summary.total_breaches == 0
        ),
        "G4_handoff_fidelity_and_impedance_floors": (
            summary.min_handoff_fidelity >= 0.96
            and summary.max_transfer_impedance <= 0.04
            and summary.mean_handoff_lift >= 0.50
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
    print(f"=== SUITE 347 (BRICK 330 / BLOCK-094 O2) VERIFICATION: {passed}/{total} GATES ===")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        json.dumps(
            {
                "block_id": summary.block_id,
                "active_blocks_after_deploy": summary.active_blocks_after_deploy,
                "o_blocks_live": summary.o_blocks_live,
                "upgraded_registry_sha256": summary.upgraded_registry_sha256,
                "mean_interchanges_verified": summary.mean_interchanges_verified,
                "min_handoff_fidelity": summary.min_handoff_fidelity,
                "max_transfer_impedance": summary.max_transfer_impedance,
                "mean_baseline_handoff_health": summary.mean_baseline_handoff_health,
                "mean_governed_handoff_health": summary.mean_governed_handoff_health,
                "mean_handoff_lift": summary.mean_handoff_lift,
                "benchmark_sha256": summary.benchmark_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
