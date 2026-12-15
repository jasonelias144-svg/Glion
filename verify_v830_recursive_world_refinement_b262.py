"""Clean-room Suite 279 verifier for Brick 262 (Glion v8.3.0 Capstone) — Glion[Recursive-WorldRefinement]."""

from __future__ import annotations

from sim_env.recursive_world_refinement_benchmark_b262 import (
    run_recursive_world_refinement_benchmark,
)


def main() -> int:
    s1 = run_recursive_world_refinement_benchmark()
    s2 = run_recursive_world_refinement_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_recursive_v1_to_v2_upgrade_succeeds_with_verified_lineage": (
            s1.upgrade_success_rate == 1.0 and s1.lineage_verified
        ),
        "G2_v2_world_dramatically_improves_super_cyclone_survival_and_fitness": (
            s1.v2_cyclone_survival == 1.0
            and s1.v2_cyclone_survival > s1.v1_cyclone_survival + 0.50
            and s1.v2_cyclone_fitness >= 0.92
            and s1.recursive_fitness_gain >= 0.55
        ),
        "G3_adversarial_membrane_and_regressive_v2_patches_blocked": (
            s1.adversarial_v2_blocked_rate == 1.0
        ),
        "G4_v2_hot_upgrade_preserves_wayfarer_reachability_and_quarantine": (
            s1.v2_reachability == 1.0 and s1.v2_rogue_quarantine_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 279 (Brick 262 / Glion v8.3.0 Capstone) — Glion[Recursive-WorldRefinement]")
    print(f"  P1 Recursive Upg : upgrade_ok={s1.upgrade_success_rate:.2f} | lineage_ok={s1.lineage_verified}")
    print(
        f"  P2 Super-Cyclone : surv={s1.v1_cyclone_survival:.2f} -> {s1.v2_cyclone_survival:.2f} | "
        f"fit={s1.v1_cyclone_fitness:.4f} -> {s1.v2_cyclone_fitness:.4f} (+{s1.recursive_fitness_gain:.4f})"
    )
    print(f"  P3 Patch Guard   : adv_v2_blocked={s1.adversarial_v2_blocked_rate:.2f}")
    print(f"  P4 Wayfarer Dock : v2_reach={s1.v2_reachability:.2f} | v2_rogue_quar={s1.v2_rogue_quarantine_rate:.2f}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
