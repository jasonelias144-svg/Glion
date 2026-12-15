"""Clean-room Suite 280 verifier for Brick 263 (Glion v8.3.0) — Glion[SecondWorld-BioluminescentAbyssForge]."""

from __future__ import annotations

from sim_env.second_world_abyss_benchmark_b263 import (
    run_second_world_abyss_benchmark,
)


def main() -> int:
    s1 = run_second_world_abyss_benchmark()
    s2 = run_second_world_abyss_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_second_world_guild_builds_repairs_quarantines_and_mdl_compiles": (
            s1.guild_completion_rate == 1.0
            and s1.repairs_recovered_total == 10
            and s1.saboteurs_blocked_total == 10
            and s1.mean_ast_saved >= 20.0
        ),
        "G2_dual_community_worlds_dock_onto_wayfarer_11_regions_100pct_reachable": (
            s1.total_wayfarer_regions == 11
            and s1.all_pairs_reachability == 1.0
            and s1.cross_world_transit_rate == 1.0
        ),
        "G3_megaplume_recursive_v1_to_v2_upgrade_lifts_survival_and_fitness": (
            s1.v1_megaplume_survival == 0.0
            and s1.v2_megaplume_survival == 1.0
            and s1.v2_megaplume_fitness >= 0.95
            and s1.recursive_fitness_gain >= 0.95
        ),
        "G4_adversarial_membrane_and_regressive_v2_patches_blocked": (
            s1.adversarial_v2_blocked_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 280 (Brick 263 / Glion v8.3.0) — Glion[SecondWorld-BioluminescentAbyssForge]")
    print(
        f"  P1 Abyss Guild   : done={s1.guild_completion_rate:.2f} | repairs={s1.repairs_recovered_total} | "
        f"sab_blk={s1.saboteurs_blocked_total} | ast_saved=-{s1.mean_ast_saved:.1f}"
    )
    print(
        f"  P2 Dual Docking  : regions={s1.total_wayfarer_regions} | reach={s1.all_pairs_reachability:.2f} | "
        f"world1_to_world2_transit={s1.cross_world_transit_rate:.2f}"
    )
    print(
        f"  P3 Megaplume Upg : surv={s1.v1_megaplume_survival:.2f} -> {s1.v2_megaplume_survival:.2f} | "
        f"fit={s1.v1_megaplume_fitness:.4f} -> {s1.v2_megaplume_fitness:.4f} (+{s1.recursive_fitness_gain:.4f})"
    )
    print(f"  P4 Patch Guard   : adv_v2_blocked={s1.adversarial_v2_blocked_rate:.2f}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
