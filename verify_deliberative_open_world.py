"""Verification Suite 58: Brick 39 — Inner-Theater-Driven Open-Ended World (DeliberativeOpenWorldRunner)."""

from __future__ import annotations

from sim_env.deliberative_open_world_runner import DeliberativeOpenWorldRunner


def main() -> None:
    runner = DeliberativeOpenWorldRunner(seed=42)
    report = runner.run_deliberative_climb(levels=8)

    assert report.levels_solved == 8, f"Expected 8 solved levels, got {report.levels_solved}"
    assert report.total_impulses_vetoed == 8, f"Expected 8 vetoed impulsive shortcuts, got {report.total_impulses_vetoed}"
    assert report.engrams_consolidated == 8, f"Expected 8 submerged engrams, got {report.engrams_consolidated}"
    assert report.intuition_guided_levels >= 4, (
        f"Expected at least 4 intuition-guided levels after domain seeding, got {report.intuition_guided_levels}"
    )
    assert report.late_mean_cost_ratio < report.early_mean_cost_ratio, (
        f"Expected late cost ratio ({report.late_mean_cost_ratio}) < early ({report.early_mean_cost_ratio})"
    )
    assert report.external_monologue_leaks == 0
    assert report.conscious_queries_issued == 0

    print(
        f"[PASS] Glion Deliberative Open-Ended World (Brick 39): "
        f"solved=L1..L{report.levels_solved} | impulses_vetoed={report.total_impulses_vetoed}/8 | "
        f"engrams_submerged={report.engrams_consolidated} | intuition_guided={report.intuition_guided_levels}/8 | "
        f"cost_ratio={report.early_mean_cost_ratio:.2f}->{report.late_mean_cost_ratio:.2f} | "
        f"queries={report.conscious_queries_issued} leaks={report.external_monologue_leaks}"
    )
    print("All Glion Deliberative Open-Ended World checks passed.")


if __name__ == "__main__":
    main()
