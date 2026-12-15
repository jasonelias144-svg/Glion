"""Clean-room Suite 270 verifier for Brick 253 (Glion v8.2.0) — Glion[Polyhedral-Morphogenesis]."""

from __future__ import annotations

import sys

from sim_env.polyhedral_morphogenesis_benchmark_b253 import (
    run_polyhedral_morphogenesis_benchmark,
)


def main() -> int:
    s1 = run_polyhedral_morphogenesis_benchmark()
    s2 = run_polyhedral_morphogenesis_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_multi_polyhedron_morphogenesis_and_euler_chi_2": (
            s1.all_euler_chi_two and s1.mean_morph_error_reduction >= 10.0
        ),
        "G2_maxwell_rigidity_and_dodecahedron_internal_bracing": (
            s1.rigid_shell_shapes_pass
            and (not s1.dodeca_unbraced_rigid)
            and s1.dodeca_braced_rigid
            and s1.dodeca_braced_euler_chi == 2
        ),
        "G3_geodesic_sphere_uniformity_and_phase_coherence": (
            s1.geodesic_radial_cv <= 0.02 and s1.geodesic_phase_coherence >= 0.85
        ),
        "G4_structural_self_healing_after_sever_and_shock": (
            s1.heal_euler_restored and s1.heal_recovery_ratio >= 0.85
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 270 (Brick 253 / Glion v8.2.0) — Glion[Polyhedral-Morphogenesis]")
    print(f"  P1 Morphogenesis: all_chi_2={s1.all_euler_chi_two} | error_reduction={s1.mean_morph_error_reduction:.1f}x")
    print(
        f"  P2 Rigidity     : shells_rigid={s1.rigid_shell_shapes_pass} | "
        f"dodeca_rigid={s1.dodeca_unbraced_rigid} -> {s1.dodeca_braced_rigid} (chi={s1.dodeca_braced_euler_chi})"
    )
    print(f"  P3 Geodesic V=42: radial_cv={s1.geodesic_radial_cv:.5f} | phase_coh={s1.geodesic_phase_coherence:.4f}")
    print(f"  P4 Self-Healing : chi_restored={s1.heal_euler_restored} | recovery={s1.heal_recovery_ratio:.4f}")
    print(f"  P5 Snapshot/Det : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell   : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
