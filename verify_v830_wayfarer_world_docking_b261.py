"""Clean-room Suite 278 verifier for Brick 261 (Glion v8.3.0) — Glion[Wayfarer-WorldDockingAndHabitation]."""

from __future__ import annotations

from sim_env.wayfarer_world_docking_benchmark_b261 import (
    run_wayfarer_world_docking_benchmark,
)


def main() -> int:
    s1 = run_wayfarer_world_docking_benchmark()
    s2 = run_wayfarer_world_docking_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_verified_world_docks_onto_wayfarer_with_10_region_reachability": (
            s1.dock_success_rate == 1.0
            and s1.total_regions_after_dock == 10
            and s1.all_pairs_reachability == 1.0
            and s1.roundtrip_home_ok
        ),
        "G2_coding_guild_survives_and_thrives_inside_world_they_coded": (
            s1.inhabitant_survival_rate == 1.0
            and s1.inhabited_fitness >= 0.90
            and s1.fitness_gain >= 0.65
            and s1.mean_final_resource_stock >= 4.0
        ),
        "G3_tampered_worlds_blocked_from_docking": (
            s1.tampered_dock_rejected_rate == 1.0
        ),
        "G4_rogue_travelers_blocked_by_community_portal_handshake": (
            s1.rogue_handshake_blocked_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 278 (Brick 261 / Glion v8.3.0) — Glion[Wayfarer-WorldDockingAndHabitation]")
    print(
        f"  P1 Live Docking  : dock_ok={s1.dock_success_rate:.2f} | regions={s1.total_regions_after_dock} | "
        f"reach={s1.all_pairs_reachability:.2f} | home_rt={s1.roundtrip_home_ok}"
    )
    print(
        f"  P2 Habitation    : surv={s1.inhabitant_survival_rate:.2f} vs barren={s1.barren_baseline_survival_rate:.2f} | "
        f"fit={s1.inhabited_fitness:.4f} vs {s1.barren_baseline_fitness:.4f} (+{s1.fitness_gain:.4f}) | "
        f"stock={s1.mean_final_resource_stock:.2f}"
    )
    print(f"  P3 Dock Security : tampered_rejected={s1.tampered_dock_rejected_rate:.2f}")
    print(f"  P4 Portal Guard  : rogue_handshake_blocked={s1.rogue_handshake_blocked_rate:.2f}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
