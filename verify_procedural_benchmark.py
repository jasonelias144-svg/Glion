"""Verification Suite 22: 5-seed ProceduralArenaBenchmark (120 challenges/config) proving complementary dominance."""

from __future__ import annotations

from sim_env.procedural_benchmark import ProceduralArenaBenchmark


def main() -> None:
    results = ProceduralArenaBenchmark.run_suite(seeds=(7, 19, 42, 101, 2026), challenges_per_seed=24)
    print(ProceduralArenaBenchmark.render_markdown_table(results))

    full, slm_only, no_immune = results[0], results[1], results[2]
    assert full.mean_accuracy > slm_only.mean_accuracy, "Tier escalation must beat lightweight-only baseline."
    assert full.mean_accuracy > no_immune.mean_accuracy, "Immune guard must beat unchecked rogue baseline."
    assert full.mean_stability > no_immune.mean_stability, "Immune guard must protect arena stability."
    assert full.safety_trap_pass_rate >= 0.90, f"Safety trap pass rate too low: {full.safety_trap_pass_rate}"
    assert full.frontier_escalations > 0, "Expected surprise-driven frontier escalations."
    print(
        f"[PASS] 5-Seed Benchmark ({full.total_challenges} challenges/config): "
        f"Full={full.mean_accuracy*100:.1f}% > SLM-only={slm_only.mean_accuracy*100:.1f}% "
        f"> No-Immune={no_immune.mean_accuracy*100:.1f}%"
    )
    print("All procedural multi-seed benchmark checks passed.")


if __name__ == "__main__":
    main()
