"""Suite 352 (Brick 335 / Glion v9.4.0) clean-room verifier for BLOCK-097 (P1) live deployment."""

from __future__ import annotations

import json
import sys

from sim_env.architects_block097_public_library_commons_benchmark_b335 import (
    DEFAULT_SEEDS,
    run_architects_block097_benchmark,
)


def main() -> int:
    summary = run_architects_block097_benchmark(seeds=DEFAULT_SEEDS)
    repeat = run_architects_block097_benchmark(seeds=DEFAULT_SEEDS)
    deterministic = summary.benchmark_sha256 == repeat.benchmark_sha256

    gates = {
        "G1_cycle7_charter_and_public_library_verified": (
            summary.charter_verified_all
            and summary.library_manifest_verified_all
            and summary.open_worlds_commit_verified_all
            and summary.codex_protocol_present_all
        ),
        "G2_live_registry_upgraded_96_to_97_p1": (
            summary.base_blocks == 96
            and summary.active_blocks_after_deploy == 97
            and summary.p_blocks_live == 1
            and summary.specialist_guilds_active == 8
            and summary.unilateral_legislative_power is False
        ),
        "G3_zero_gatekeeping_or_tamper_breaches": (
            summary.total_epochs_simulated == 375 and summary.total_breaches == 0
        ),
        "G4_effective_access_integrity_and_lift_floors": (
            summary.min_effective_access >= 0.96
            and summary.min_manifest_integrity_rate == 1.0
            and summary.max_formal_vs_effective_gap <= 0.04
            and summary.mean_commons_health_lift >= 0.15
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
    print(f"=== SUITE 352 (BRICK 335 / BLOCK-097 P1) VERIFICATION: {passed}/{total} GATES ===")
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
                "total_epochs_simulated": summary.total_epochs_simulated,
                "mean_commons_audits_verified": summary.mean_commons_audits_verified,
                "min_effective_access": summary.min_effective_access,
                "min_manifest_integrity_rate": summary.min_manifest_integrity_rate,
                "max_formal_vs_effective_gap": summary.max_formal_vs_effective_gap,
                "mean_baseline_commons_health": summary.mean_baseline_commons_health,
                "mean_governed_commons_health": summary.mean_governed_commons_health,
                "mean_commons_health_lift": summary.mean_commons_health_lift,
                "benchmark_sha256": summary.benchmark_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
