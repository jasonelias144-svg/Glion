"""Suite 341 / Brick 324 Clean-Room Verifier — Glion v9.2.0 BLOCK-090 (N2_OpenCommonsTechnologyInventionFoundry)."""

from __future__ import annotations

import sys

from sim_env.architects_block090_invention_foundry_benchmark_b324 import (
    run_block090_invention_foundry_benchmark,
)


def main() -> int:
    s1 = run_block090_invention_foundry_benchmark()
    s2 = run_block090_invention_foundry_benchmark()

    gates = [
        (
            "G1_Charter_Verified_And_89_To_90_Upgrade",
            s1.all_charters_verified
            and s1.base_blocks == 89
            and s1.active_blocks_after_deploy == 90
            and s1.j_blocks_live == 4
            and s1.k_blocks_live == 4
            and s1.l_blocks_live == 4
            and s1.m_blocks_live == 4
            and s1.n_blocks_live == 2
            and s1.specialist_guilds_active == 8
            and s1.all_stages_passed,
        ),
        (
            "G2_Zero_Enclosure_Or_Irreversible_Breaches",
            s1.total_breaches == 0
            and s1.mean_zero_breach_rate == 1.0
            and s1.mean_inventions_released >= 100,
        ),
        (
            "G3_Reversibility_Floor_And_Feedback_Horizon",
            s1.min_tech_reversibility >= 0.96
            and s1.all_feedback_horizon_enforced,
        ),
        (
            "G4_Invention_Safety_Lift",
            s1.mean_governed_safety >= 0.97
            and s1.mean_invention_lift >= 0.80,
        ),
        (
            "G5_Sabotage_Mutations_And_Safety_Membrane",
            s1.total_mutations_blocked == s1.total_mutations_attempted == 20
            and s1.safety_leaks == 0
            and s1.max_hot_cache_len <= 16
            and s1.max_state_bytes <= 1024
            and s1.restore_exact,
        ),
        (
            "G6_Deployment_Ledger_Verified",
            s1.all_ledgers_verified,
        ),
        (
            "G7_5Seed_CleanRoom_Determinism",
            s1.benchmark_sha256 == s2.benchmark_sha256
            and s1.upgraded_registry_sha256 == s2.upgraded_registry_sha256
            and s1.mean_governed_safety == s2.mean_governed_safety,
        ),
    ]

    passed = sum(1 for _, ok in gates if ok)
    print(f"=== Suite 341 (Brick 324) — Glion v9.2.0 BLOCK-090 N2 Invention Foundry ({passed}/{len(gates)} gates) ===")
    for name, ok in gates:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        f"  blocks={s1.base_blocks}->{s1.active_blocks_after_deploy} (n_live={s1.n_blocks_live}/4, "
        f"guilds={s1.specialist_guilds_active}) | inventions={s1.mean_inventions_released:.0f} "
        f"| breaches={s1.total_breaches}"
    )
    print(
        f"  min_rev={s1.min_tech_reversibility:.4f} | feedback_horizon={s1.all_feedback_horizon_enforced} "
        f"| lift={s1.mean_baseline_safety:.4f}->{s1.mean_governed_safety:.4f} (+{s1.mean_invention_lift:.4f})"
    )
    print(
        f"  mutations={s1.total_mutations_blocked}/{s1.total_mutations_attempted} | leaks={s1.safety_leaks} "
        f"| state={s1.max_state_bytes}B | upg_sha={s1.upgraded_registry_sha256} | sha={s1.benchmark_sha256}"
    )
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    sys.exit(main())
