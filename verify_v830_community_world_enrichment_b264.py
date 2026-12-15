"""Clean-room Suite 281 verifier for Brick 264 (Glion v8.3.0) — Glion[CommunityWorld-EnrichmentAndFauna]."""

from __future__ import annotations

from sim_env.community_world_enrichment_benchmark_b264 import (
    run_community_world_enrichment_benchmark,
)


def main() -> int:
    s1 = run_community_world_enrichment_benchmark()
    s2 = run_community_world_enrichment_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_enrichment_guild_builds_all_four_fauna_and_function_bricks": (
            s1.enrichment_completion_rate == 1.0
            and s1.repairs_recovered_total == 10
            and s1.saboteurs_blocked_total == 10
        ),
        "G2_mdl_compiled_enrichment_pack_saves_ast_and_blocks_membrane_attack": (
            s1.mean_ast_saved >= 20.0 and s1.membrane_blocked_rate == 1.0
        ),
        "G3_all_four_existing_world_layers_strictly_improved": (
            s1.worlds_improved_count == 4
        ),
        "G4_biosphere_vitality_index_dramatic_lift": (
            s1.enriched_vitality >= 0.92 and s1.vitality_gain >= 0.80
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 281 (Brick 264 / Glion v8.3.0) — Glion[CommunityWorld-EnrichmentAndFauna]")
    print(
        f"  P1 Enrich Guild  : done={s1.enrichment_completion_rate:.2f} | repairs={s1.repairs_recovered_total} | "
        f"sab_blk={s1.saboteurs_blocked_total}"
    )
    print(f"  P2 MDL/Membrane  : ast_saved=-{s1.mean_ast_saved:.1f} | membrane_blocked={s1.membrane_blocked_rate:.2f}")
    print(
        f"  P3 Ecosystem Lift: worlds_improved={s1.worlds_improved_count}/4 | "
        f"vitality={s1.baseline_vitality:.4f} -> {s1.enriched_vitality:.4f} (+{s1.vitality_gain:.4f})"
    )
    print(f"  P4 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P5 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
