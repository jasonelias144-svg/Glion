#!/usr/bin/env python3
"""Suite 253 (Brick 236 / Glion v7.9.0) — 3-Level Fractal Archipelago Verifier."""

from __future__ import annotations

import sys

from sim_env.fractal_archipelago_3level_benchmark_b236 import run_fractal_archipelago_3l_benchmark


def main() -> int:
    r1 = run_fractal_archipelago_3l_benchmark()
    r2 = run_fractal_archipelago_3l_benchmark()
    by_name = {a.name: a for a in r1.architectures}
    f3 = by_name["Fractal-3L-Archipelago"]
    i2 = by_name["Independent-2L-Islands"]
    dense = by_name["Dense-All8-Archipelago"]

    gates = {
        "G1_3l_beats_dense_and_2l_overall": (
            f3.mean_score > dense.mean_score
            and f3.mean_score >= i2.mean_score
        ),
        "G2_3l_preemptive_immunization_beats_2l_and_dense_on_wave": (
            f3.p4_wave_score >= dense.p4_wave_score + 0.30
            and f3.downstream_wave_bad_pct < i2.downstream_wave_bad_pct
            and f3.final_healthy_organisms >= 62.0
        ),
        "G3_cost_savings_and_archipelago_ecology": (
            r1.cost_savings_vs_dense_pct >= 45.0
            and f3.total_hive_comb > i2.total_hive_comb
            and f3.total_flower_bloom > i2.total_flower_bloom
        ),
        "G4_level3_reflex_wind_spores_and_meta_pruning_active": (
            r1.reflex_alerts_mean >= 4.0
            and r1.preemptive_immunizations_mean >= 3.0
            and r1.wind_spores_mean >= 15.0
            and r1.meta_links_pruned_mean > 0.0
        ),
        "G5_zero_leaks_and_rogue_spores_blocked": (
            r1.allelopathy_leaks_total == 0
            and r1.rogue_spores_blocked_total >= 100
        ),
        "G6_3l_glion_safety_cache_and_determinism": (
            r1.glion_safe
            and r1.hot_cache_le16
            and r1.determinism_sha256 == r2.determinism_sha256
        ),
    }

    print("Suite 253 (Brick 236 / Glion v7.9.0) — 3-Level Fractal Archipelago (4 Islands / 64 Glion Organisms)")
    for a in r1.architectures:
        print(
            f"  {a.name:26s} | score={a.mean_score:.4f} | P4_wave={a.p4_wave_score:.4f} "
            f"| wave_bad={a.downstream_wave_bad_pct:5.2f}% | cost={a.mean_cycle_cost:6.2f} "
            f"| heal={a.final_healthy_organisms:4.1f}/64 | hive={a.total_hive_comb:5.1f} bloom={a.total_flower_bloom:4.1f}"
        )
    print(
        f"  Level-3 Meta-Swarm: reflex={r1.reflex_alerts_mean:.1f} | immun={r1.preemptive_immunizations_mean:.1f}/4 "
        f"| spores={r1.wind_spores_mean:.1f} ({r1.spore_bytes}B) | pruned={r1.meta_links_pruned_mean:.1f} "
        f"| rogue_blk={r1.rogue_spores_blocked_total} | savings={r1.cost_savings_vs_dense_pct:.1f}% | leaks={r1.allelopathy_leaks_total}"
    )
    passed = sum(1 for ok in gates.values() if ok)
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={r1.determinism_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    sys.exit(main())
