"""Clean-room Suite 273 verifier for Brick 256 (Glion v8.2.0) — Glion[WayfarerGeometry-PortalsAndCrystalCave]."""

from __future__ import annotations

from sim_env.wayfarer_portals_crystal_cave_benchmark_b256 import (
    run_wayfarer_portals_crystal_cave_benchmark,
)


def main() -> int:
    s1 = run_wayfarer_portals_crystal_cave_benchmark()
    s2 = run_wayfarer_portals_crystal_cave_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_full_bidirectional_portal_reachability_and_roundtrips": (
            s1.all_pairs_reachability == 1.0 and s1.bidirectional_roundtrips_ok
        ),
        "G2_single_glion_crystal_lattice_stacking_underground_and_underwater": (
            s1.distinct_lattices_grown == 4
            and s1.both_chambers_grown
            and s1.mean_shared_vertices >= 5.0
            and s1.max_bond_length_cv <= 0.05
        ),
        "G3_cross_world_portal_crystal_synergy_beats_isolated": (
            s1.portal_connected_fitness >= 0.85 and s1.fitness_gain >= 0.45
        ),
        "G4_portal_gateway_byzantine_rogue_quarantine": (
            s1.rogue_portal_quarantine_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 273 (Brick 256 / Glion v8.2.0) — Glion[WayfarerGeometry-PortalsAndCrystalCave]")
    print(f"  P1 Portals       : reachability={s1.all_pairs_reachability:.2f} | roundtrips_ok={s1.bidirectional_roundtrips_ok}")
    print(
        f"  P2 Crystal Cave  : lattices={s1.distinct_lattices_grown}/4 | both_chambers={s1.both_chambers_grown} | "
        f"shared_verts={s1.mean_shared_vertices:.2f} | max_bond_cv={s1.max_bond_length_cv:.5f}"
    )
    print(
        f"  P3 Synergy Fit   : portals_on={s1.portal_connected_fitness:.4f} vs isolated={s1.isolated_no_portal_fitness:.4f} "
        f"(+{s1.fitness_gain:.4f})"
    )
    print(f"  P4 Portal Guard  : rogue_quarantine={s1.rogue_portal_quarantine_rate:.2f}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
