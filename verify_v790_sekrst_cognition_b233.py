#!/usr/bin/env python3
"""Suite 250 (Brick 233 / Glion v7.9.0 Opener) — Šekrst Minimal-Cognition Verifier."""

from __future__ import annotations

import sys

from sim_env.sekrst_cognition_benchmark_b233 import run_sekrst_cognition_benchmark


def main() -> int:
    s1 = run_sekrst_cognition_benchmark()
    s2 = run_sekrst_cognition_benchmark()

    gates = {
        "G1_stress_priming_anticipation": (
            s1.primed_slowdown_energy > s1.fresh_slowdown_energy + 0.10
            and s1.primed_slowdown_step < s1.fresh_slowdown_step
        ),
        "G2_spitzen_blend_beats_additive_and_off": (
            s1.blend_efficiency > s1.additive_efficiency
            and s1.blend_efficiency > s1.off_efficiency
            and s1.blend_jitter < s1.additive_jitter
            and s1.blend_jitter < s1.off_jitter
        ),
        "G3_wound_recovery_beats_frozen_control": (
            s1.active_recovery_ratio > s1.frozen_recovery_ratio + 0.15
            and s1.active_post_pop > s1.frozen_post_pop
        ),
        "G4_distributed_memory_and_damage_survival": (
            s1.persistent_harvest > s1.reset_harvest
            and s1.persistent_dmg_harvest > s1.reset_dmg_harvest
        ),
        "G5_anastomosis_pruning_and_recycling": (
            s1.peak_alpha > 0.0
            and s1.mean_pruned > 0.0
            and s1.mean_recycled > 0.0
        ),
        "G6_glion_safety_cache_and_determinism": (
            s1.glion_safe
            and s1.hot_cache_le16
            and s1.state_bytes <= 768
            and s1.result_sha256 == s2.result_sha256
        ),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print(f"Suite 250 (Brick 233 / Glion v7.9.0) — Šekrst Minimal-Cognition Substrate")
    print(
        f"  P1 Stress Priming : primed_E={s1.primed_slowdown_energy:.3f} (step {s1.primed_slowdown_step:.1f}) "
        f"vs fresh_E={s1.fresh_slowdown_energy:.3f} (step {s1.fresh_slowdown_step:.1f})"
    )
    print(
        f"  P2 Spitzenkörper  : blend D/L={s1.blend_efficiency:.4f} (jitter={s1.blend_jitter:.4f}) "
        f"| add D/L={s1.additive_efficiency:.4f} (jitter={s1.additive_jitter:.4f}) "
        f"| off D/L={s1.off_efficiency:.4f} (jitter={s1.off_jitter:.4f})"
    )
    print(
        f"  P3 35% Wound Recov: active={s1.active_post_pop:.1f}/{s1.pre_damage_pop:.1f} "
        f"({s1.active_recovery_ratio:.2f}x, repop={s1.active_wound_repop:.1f}) "
        f"vs frozen={s1.frozen_post_pop:.1f}/{s1.pre_damage_pop:.1f} "
        f"({s1.frozen_recovery_ratio:.2f}x, repop={s1.frozen_wound_repop:.1f})"
    )
    print(
        f"  P4 Distrib Memory : intact pers={s1.persistent_harvest:.4f} vs reset={s1.reset_harvest:.4f} "
        f"| 30%-dmg pers={s1.persistent_dmg_harvest:.4f} vs reset={s1.reset_dmg_harvest:.4f}"
    )
    print(
        f"  P5 Topology/Safety: peak_alpha={s1.peak_alpha:.3f} final_alpha={s1.final_alpha:.3f} "
        f"pruned={s1.mean_pruned:.1f} recycled={s1.mean_recycled:.2f} "
        f"bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}"
    )
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
