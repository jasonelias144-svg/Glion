#!/usr/bin/env python3
"""Suite 252 (Brick 235 / Glion v7.9.0) — Fractal Glion-Level Biosphere Swarm Verifier."""

from __future__ import annotations

import sys

from sim_env.fractal_glion_biosphere_benchmark_b235 import run_fractal_biosphere_benchmark


def main() -> int:
    r1 = run_fractal_biosphere_benchmark()
    r2 = run_fractal_biosphere_benchmark()
    by_name = {a.name: a for a in r1.architectures}
    frac = by_name["Fractal-GlionSwarm[Ant+Myco+Bee]"]
    dense = by_name["Dense-All8-Biosphere"]
    iso = by_name["Isolated-Unlinked-Guilds"]

    gates = {
        "G1_fractal_beats_dense_and_isolated_overall": (
            frac.mean_combined_score > dense.mean_combined_score
            and frac.mean_combined_score > iso.mean_combined_score + 0.30
        ),
        "G2_fractal_crushes_cordyceps_varroa_sabotage": (
            frac.p4_sabotage_score >= dense.p4_sabotage_score + 0.35
            and frac.bad_call_pct < 5.0
            and frac.final_healthy_organisms >= 14.0
        ),
        "G3_cost_savings_and_ecological_mutualism": (
            r1.cost_savings_vs_dense_pct >= 40.0
            and frac.mean_hive_comb > dense.mean_hive_comb
            and frac.mean_flower_bloom > dense.mean_flower_bloom
        ),
        "G4_subterranean_mycolink_and_pruning_active": (
            r1.cross_guild_carbon_mean > 0.0
            and r1.cross_guild_phos_mean > 0.0
            and r1.total_hotswaps_mean >= 6.0
            and r1.links_pruned_mean > 0.0
        ),
        "G5_zero_allelopathy_leaks": (r1.allelopathy_leaks_total == 0),
        "G6_fractal_glion_safety_cache_and_determinism": (
            r1.glion_safe
            and r1.hot_cache_le16
            and r1.determinism_sha256 == r2.determinism_sha256
        ),
    }

    print("Suite 252 (Brick 235 / Glion v7.9.0) — Fractal Glion-Level Biosphere Swarm (Ants + Mycelium + Bees)")
    for a in r1.architectures:
        print(
            f"  {a.name:33s} | ant={a.mean_ant_score:.3f} bee={a.mean_bee_score:.3f} "
            f"| comb={a.mean_combined_score:.4f} | P4={a.p4_sabotage_score:.4f} "
            f"| cost={a.mean_cycle_cost:6.2f} | bad={a.bad_call_pct:5.2f}% "
            f"| heal={a.final_healthy_organisms:4.1f}/16 | hive={a.mean_hive_comb:5.1f} bloom={a.mean_flower_bloom:4.1f}"
        )
    print(
        f"  Subterranean MycoLink: C={r1.cross_guild_carbon_mean:.1f} P={r1.cross_guild_phos_mean:.1f} "
        f"| swaps={r1.total_hotswaps_mean:.1f} | pruned={r1.links_pruned_mean:.1f} "
        f"| savings={r1.cost_savings_vs_dense_pct:.1f}% | leaks={r1.allelopathy_leaks_total}"
    )
    passed = sum(1 for ok in gates.values() if ok)
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{len(gates)} gates passed | sha={r1.determinism_sha256}")
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    sys.exit(main())
