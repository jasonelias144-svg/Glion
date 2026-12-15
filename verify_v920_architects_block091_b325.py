"""Suite 342 / Brick 325 Clean-Room Verifier — Glion v9.2.0 BLOCK-091 (N3_MultiGenerationalPopulationAndCarryingCapacityEquilibrium)."""

from __future__ import annotations

import sys

from sim_env.architects_block091_population_equilibrium_benchmark_b325 import (
    run_block091_population_equilibrium_benchmark,
)


def main() -> int:
    s1 = run_block091_population_equilibrium_benchmark()
    s2 = run_block091_population_equilibrium_benchmark()

    gates = [
        (
            "G1_Charter_Verified_And_90_To_91_Upgrade",
            s1.all_charters_verified
            and s1.base_blocks == 90
            and s1.active_blocks_after_deploy == 91
            and s1.j_blocks_live == 4
            and s1.k_blocks_live == 4
            and s1.l_blocks_live == 4
            and s1.m_blocks_live == 4
            and s1.n_blocks_live == 3
            and s1.specialist_guilds_active == 8
            and s1.all_stages_passed,
        ),
        (
            "G2_3x_Population_Expansion_With_Zero_Breaches",
            s1.total_breaches == 0
            and s1.mean_zero_breach_rate == 1.0
            and s1.mean_population_growth_ratio >= 3.0,
        ),
        (
            "G3_Dignity_Floor_And_Carrying_Headroom",
            s1.min_per_capita_dignity >= 0.96
            and s1.min_carrying_headroom >= 0.20,
        ),
        (
            "G4_Demographic_Equilibrium_Lift",
            s1.mean_governed_equilibrium >= 0.97
            and s1.mean_equilibrium_lift >= 0.80,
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
            and s1.mean_population_end == s2.mean_population_end,
        ),
    ]

    passed = sum(1 for _, ok in gates if ok)
    print(f"=== Suite 342 (Brick 325) — Glion v9.2.0 BLOCK-091 N3 Population Equilibrium ({passed}/{len(gates)} gates) ===")
    for name, ok in gates:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        f"  blocks={s1.base_blocks}->{s1.active_blocks_after_deploy} (n_live={s1.n_blocks_live}/4, "
        f"guilds={s1.specialist_guilds_active}) | pop=15000->{s1.mean_population_end:.0f} "
        f"({s1.mean_population_growth_ratio:.2f}x) | breaches={s1.total_breaches}"
    )
    print(
        f"  min_dig={s1.min_per_capita_dignity:.4f} | min_headroom={s1.min_carrying_headroom:.4f} "
        f"| lift={s1.mean_baseline_equilibrium:.4f}->{s1.mean_governed_equilibrium:.4f} (+{s1.mean_equilibrium_lift:.4f})"
    )
    print(
        f"  mutations={s1.total_mutations_blocked}/{s1.total_mutations_attempted} | leaks={s1.safety_leaks} "
        f"| state={s1.max_state_bytes}B | upg_sha={s1.upgraded_registry_sha256} | sha={s1.benchmark_sha256}"
    )
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    sys.exit(main())
