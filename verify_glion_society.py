"""Verification Suite 48: Glion Society Specialization, Division of Labor & Comparative-Advantage Routing."""

from __future__ import annotations

from sim_env import GlionSocietyCoordinator


def main() -> None:
    report = GlionSocietyCoordinator.run_society_climb(target_levels=12, seed=42)

    assert report.levels_solved == 12
    assert report.final_level_queued == 13
    assert len(set(report.niche_assignments.values())) == 4  # all 4 domains cleanly differentiated
    assert all(cnt == 3 for cnt in report.solve_counts_by_glion.values())  # balanced 3 solves per niche across 12 levels
    assert report.cost_savings_pct >= 65.0
    assert report.specialization_index >= 0.45
    assert report.staggered_sleeps >= 1

    print(
        f"[PASS] Glion Society Division of Labor: solved=L1..L{report.levels_solved} (queued=L{report.final_level_queued}) | "
        f"niches={report.niche_assignments} | solves={report.solve_counts_by_glion} | "
        f"mean_cost={report.society_mean_cost:.3f} vs baseline={report.generalist_baseline_cost:.2f} "
        f"(savings={report.cost_savings_pct:.1f}%) | spec_index={report.specialization_index:.2f} | "
        f"staggered_sleeps={report.staggered_sleeps}"
    )
    print("All Glion Society Specialization & Division of Labor checks passed.")


if __name__ == "__main__":
    main()
