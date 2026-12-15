"""Clean-room Suite 272 verifier for Brick 255 (Glion v8.2.0 Capstone) — Glion[Overseer-3DArchitecture]."""

from __future__ import annotations

from sim_env.overseer_3d_architecture_benchmark_b255 import (
    run_overseer_3d_architecture_benchmark,
)


def main() -> int:
    s1 = run_overseer_3d_architecture_benchmark()
    s2 = run_overseer_3d_architecture_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_four_polyhedron_3d_complex_chi2_rigid_and_coverage": (
            s1.all_modules_chi_two and s1.all_modules_rigid and s1.mean_octant_coverage >= 0.75
        ),
        "G2_sandbox_verified_bridge_law_evolution_and_security": (
            s1.bridge_law_generation == 2 and s1.security_blocked_rate == 1.0
        ),
        "G3_perturbation_and_byzantine_integrity_beats_baseline": (
            s1.full_integrity_score >= 0.92
            and s1.integrity_gain >= 0.45
            and s1.full_quarantine_rate >= 0.99
            and s1.baseline_quarantine_rate <= 0.01
        ),
        "G4_inter_module_consensus_speedup_under_sabotage": (
            s1.consensus_speedup_ratio >= 100.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 272 (Brick 255 / Glion v8.2.0 Capstone) — Glion[Overseer-3DArchitecture]")
    print(
        f"  P1 3D Complex    : chi2_4/4={s1.all_modules_chi_two} | rigid_4/4={s1.all_modules_rigid} | "
        f"pts={s1.total_glion_points} lines={s1.total_living_lines} | octant_cov={s1.mean_octant_coverage:.2f}"
    )
    print(f"  P2 Law/Security  : bridge_gen={s1.bridge_law_generation} | adv_blocked={s1.security_blocked_rate:.2f}")
    print(
        f"  P3 B_arch Score  : full={s1.full_integrity_score:.4f} vs baseline={s1.baseline_integrity_score:.4f} "
        f"(+{s1.integrity_gain:.4f}) | quar={s1.full_quarantine_rate:.2f} vs {s1.baseline_quarantine_rate:.2f}"
    )
    print(
        f"  P4 Consensus     : full_mse={s1.full_consensus_mse:.4f} vs base_mse={s1.baseline_consensus_mse:.4f} "
        f"({s1.consensus_speedup_ratio:.1f}x better)"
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
