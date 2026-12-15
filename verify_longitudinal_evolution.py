"""Verification Suite 97: Brick 79 — 7-Day (168-Hour) Longitudinal Organism & Goal-Horizon Benchmark."""

from __future__ import annotations

from model_avatar import LongitudinalEvolutionEngine


def main() -> None:
    rep = LongitudinalEvolutionEngine().run_7day_benchmark()

    assert rep.total_days == 7
    assert rep.total_hours_simulated == 168
    assert rep.long_term_goals_completed >= 2
    assert rep.mastery_monotonic is True
    assert rep.mastery_day7 > rep.mastery_day1
    assert rep.nights_adenosine_cleared == 7
    assert rep.burnout_days == 0
    assert rep.min_energy_across_week > 0.25
    assert rep.total_shocks_handled >= 5
    assert rep.total_rem_breakthroughs >= 42
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 79 7-Day Longitudinal Organism Evolution: "
        f"days={rep.total_days} ({rep.total_hours_simulated}h), "
        f"goals_completed={rep.long_term_goals_completed} (next='{rep.next_goal_spawned_id}'), "
        f"mastery={rep.mastery_day1:.3f}->{rep.mastery_day7:.3f} (monotonic={rep.mastery_monotonic}), "
        f"nights_cleared={rep.nights_adenosine_cleared}/7, burnout_days={rep.burnout_days}, "
        f"min_energy={rep.min_energy_across_week:.2f}, rem_breakthroughs={rep.total_rem_breakthroughs}, "
        f"lake_engrams={rep.final_lake_engrams}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
