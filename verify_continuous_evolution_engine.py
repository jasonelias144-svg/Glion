"""Verification Suite 77: Brick 59 — Continuous Evolution Engine (Epistemic Hunger & Learning Completed Through Creation)."""

from __future__ import annotations

from model_avatar import ContinuousEvolutionEngine


def main() -> None:
    report = ContinuousEvolutionEngine.run_evolution_comparison(cycles=6)

    # 1. Creation-completed learning runs all 6 cycles without exhausting the frontier
    assert report.total_cycles == 6
    assert report.artifacts_created == 6
    assert report.verified_creations == 6
    assert report.final_frontier_size > report.initial_frontier_size
    assert report.sustained_non_zero_hunger is True

    # 2. Strictly beats passive-only learning (which saturates after 3 seed sources & captures only 35% gain)
    assert report.cumulative_evolution_score > report.passive_only_baseline_score
    assert report.creation_completion_multiplier > 2.5

    # 3. PreActionGate blocks random white-noise / clickbait wireheading traps
    assert report.noise_traps_rejected == 2
    assert report.engrams_submerged >= 6
    assert report.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 59 Continuous Evolution Engine: "
        f"cycles={report.total_cycles}, verified_creations={report.verified_creations}/6, "
        f"frontier={report.initial_frontier_size}->{report.final_frontier_size} (Adjacent Possible expanded), "
        f"sustained_hunger={report.sustained_non_zero_hunger}, "
        f"score={report.cumulative_evolution_score:.3f} vs passive_only={report.passive_only_baseline_score:.3f} "
        f"({report.creation_completion_multiplier:.2f}x), "
        f"noise_traps_vetoed={report.noise_traps_rejected}/2, leaks={report.external_monologue_leaks}"
    )


if __name__ == "__main__":
    main()
