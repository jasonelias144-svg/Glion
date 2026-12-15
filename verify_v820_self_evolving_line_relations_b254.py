"""Clean-room Suite 271 verifier for Brick 254 (Glion v8.2.0) — Glion[SelfEvolving-LineRelations]."""

from __future__ import annotations

from sim_env.self_evolving_line_relations_benchmark_b254 import (
    run_self_evolving_line_relations_benchmark,
)


def main() -> int:
    s1 = run_self_evolving_line_relations_benchmark()
    s2 = run_self_evolving_line_relations_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_sandbox_verified_gen1_and_mdl_gen2_law_evolution": (
            s1.gen1_accepted and s1.gen2_mdl_accepted and s1.gen2_ast_reduction >= 10
        ),
        "G2_evolved_law_beats_naive_consensus_and_quarantine": (
            s1.mse_speedup_ratio >= 5.0
            and s1.evolved_quarantine_rate >= 0.99
            and s1.naive_quarantine_rate <= 0.01
            and s1.evolved_max_mult >= 3
        ),
        "G3_evolved_law_tightens_3d_living_line_geometry": (
            s1.evolved_edge_err < s1.naive_edge_err * 0.85
        ),
        "G4_adversarial_escape_membrane_and_regression_blocked": (
            s1.adversarial_blocked_rate == 1.0 and s1.lineage_auditable
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 271 (Brick 254 / Glion v8.2.0) — Glion[SelfEvolving-LineRelations]")
    print(f"  P1 Law Evolution : gen1={s1.gen1_accepted} | gen2_mdl={s1.gen2_mdl_accepted} (-{s1.gen2_ast_reduction} AST nodes)")
    print(
        f"  P2 3D Consensus  : evolved_mse={s1.evolved_consensus_mse:.4f} vs naive_mse={s1.naive_consensus_mse:.4f} "
        f"({s1.mse_speedup_ratio:.1f}x better) | mult={s1.evolved_max_mult} vs {s1.naive_max_mult}"
    )
    print(
        f"  P3 Geo/Quarantine: edge_err={s1.evolved_edge_err:.4f} vs {s1.naive_edge_err:.4f} | "
        f"quarantine={s1.evolved_quarantine_rate:.2f} vs {s1.naive_quarantine_rate:.2f}"
    )
    print(f"  P4 Security/Audit: adv_blocked={s1.adversarial_blocked_rate:.2f} | lineage_ok={s1.lineage_auditable}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
