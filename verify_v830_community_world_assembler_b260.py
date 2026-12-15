"""Clean-room Suite 277 verifier for Brick 260 (Glion v8.3.0) — Glion[CommunityWorld-Assembler]."""

from __future__ import annotations

from sim_env.community_world_assembler_benchmark_b260 import (
    run_community_world_assembler_benchmark,
)


def main() -> int:
    s1 = run_community_world_assembler_benchmark()
    s2 = run_community_world_assembler_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_multi_brick_integration_assembly_and_crucible_pass": (
            s1.assembly_pass_rate == 1.0 and s1.live_tick_verified_rate == 1.0
        ),
        "G2_mdl_complexity_compression_via_fork_verify_patcher": (
            s1.mdl_optimized_rate == 1.0 and s1.mean_ast_nodes_saved >= 20.0
        ),
        "G3_incomplete_world_blueprints_rejected": (
            s1.incomplete_blocked_rate == 1.0
        ),
        "G4_tampered_worlds_and_membrane_attacks_blocked": (
            s1.tamper_blocked_rate == 1.0 and s1.membrane_blocked_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 277 (Brick 260 / Glion v8.3.0) — Glion[CommunityWorld-Assembler]")
    print(f"  P1 World Compile : pass={s1.assembly_pass_rate:.2f} | live_tick_ok={s1.live_tick_verified_rate:.2f}")
    print(f"  P2 MDL Optimize  : mdl_rate={s1.mdl_optimized_rate:.2f} | ast_saved=-{s1.mean_ast_nodes_saved:.1f} nodes")
    print(f"  P3 Incomplete Rej: incomplete_blocked={s1.incomplete_blocked_rate:.2f}")
    print(f"  P4 Tamper/Guard  : tamper_blocked={s1.tamper_blocked_rate:.2f} | membrane_blocked={s1.membrane_blocked_rate:.2f}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
