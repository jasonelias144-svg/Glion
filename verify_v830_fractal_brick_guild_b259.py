"""Clean-room Suite 276 verifier for Brick 259 (Glion v8.3.0) — Glion[FractalBrick-GuildProtocol]."""

from __future__ import annotations

from sim_env.fractal_brick_guild_benchmark_b259 import (
    run_fractal_brick_guild_benchmark,
)


def main() -> int:
    s1 = run_fractal_brick_guild_benchmark()
    s2 = run_fractal_brick_guild_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_collaborative_guild_completes_all_four_micro_bricks": (
            s1.guild_completion_rate == 1.0 and s1.distinct_contributors == 4
        ),
        "G2_division_of_labor_beats_lone_overloaded_coder": (
            s1.guild_completion_rate >= s1.lone_coder_completion_rate + 0.40
            and s1.guild_max_energy_per_coder < s1.lone_max_energy_per_coder
        ),
        "G3_closed_loop_crucible_self_repair_recovery": (
            s1.repair_recovery_rate == 1.0
        ),
        "G4_byzantine_saboteur_coders_quarantined_and_reassigned": (
            s1.saboteur_quarantine_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    print("Suite 276 (Brick 259 / Glion v8.3.0) — Glion[FractalBrick-GuildProtocol]")
    print(
        f"  P1 Guild Sprint  : guild_done={s1.guild_completion_rate:.2f} vs lone={s1.lone_coder_completion_rate:.2f} | "
        f"authors={s1.distinct_contributors}/4"
    )
    print(
        f"  P2 Metabolic Load: guild_maxE={s1.guild_max_energy_per_coder:.3f} vs lone_maxE={s1.lone_max_energy_per_coder:.3f}"
    )
    print(f"  P3 Self-Repair   : repair_recovery={s1.repair_recovery_rate:.2f}")
    print(f"  P4 Sabotage Guard: saboteur_quarantine={s1.saboteur_quarantine_rate:.2f}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(1 for ok in gates.values() if ok)
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={s1.result_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
