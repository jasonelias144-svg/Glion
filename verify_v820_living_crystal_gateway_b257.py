"""Clean-room Suite 274 verifier for Brick 257 (Glion v8.2.0) — Glion[LivingCrystal-GatewayCoupling]."""

from __future__ import annotations

from sim_env.living_crystal_gateway_benchmark_b257 import (
    run_living_crystal_gateway_benchmark,
)


def main() -> int:
    s1 = run_living_crystal_gateway_benchmark()
    s2 = run_living_crystal_gateway_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_geometry_construction_grows_coupled_underground_underwater_crystals": (
            s1.constructed_open_crystals == 4
            and s1.constructed_stacked_layers == 16
            and s1.both_chambers_active
            and s1.max_bond_cv <= 0.05
        ),
        "G2_geometry_damage_fractures_crystals_and_healing_reopens_all_four": (
            s1.fractured_open_crystals <= 1 and s1.healed_open_crystals == 4
        ),
        "G3_all_island_species_guilds_cross_through_crystals_and_return": (
            s1.all_species_roundtrip_rate == 1.0
        ),
        "G4_evolved_aperture_synergy_and_crystal_prism_quarantine": (
            s1.evolved_aperture_bandwidth > s1.naive_aperture_bandwidth * 1.8
            and s1.fitness_gain >= 0.45
            and s1.rogue_prism_quarantine_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 274 (Brick 257 / Glion v8.2.0) — Glion[LivingCrystal-GatewayCoupling]")
    print(
        f"  P1 Morphic Sync  : open={s1.constructed_open_crystals}/4 | stacked_layers={s1.constructed_stacked_layers} | "
        f"both_chambers={s1.both_chambers_active} | max_bond_cv={s1.max_bond_cv:.5f}"
    )
    print(
        f"  P2 Fracture/Heal : damaged_open={s1.fractured_open_crystals}/4 -> healed_open={s1.healed_open_crystals}/4"
    )
    print(f"  P3 All Species   : roundtrip_rate={s1.all_species_roundtrip_rate:.2f} (terrestrial/aerial/aquatic/amphibious)")
    print(
        f"  P4 Aperture/Prism: bw={s1.evolved_aperture_bandwidth:.2f} vs naive={s1.naive_aperture_bandwidth:.2f} | "
        f"fit={s1.connected_species_fitness:.4f} vs {s1.unbuilt_species_fitness:.4f} (+{s1.fitness_gain:.4f}) | "
        f"prism_quar={s1.rogue_prism_quarantine_rate:.2f}"
    )
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
