"""Verification Suite 95: Brick 77 — 3-Horizon Hierarchical Action Planning, Internal Simulation & Dynamic Replanning."""

from __future__ import annotations

from model_avatar import HierarchicalActionPlanner


def main() -> None:
    rep = HierarchicalActionPlanner().run_two_horizon_benchmark()

    assert rep.long_term_goals_completed == 2
    assert rep.next_goal_spawned_id == "ltg_3_cross_civilization_synthesis"
    assert rep.final_dist_goal1 <= 0.06
    assert rep.final_dist_goal2 <= 0.06
    assert rep.internal_actions_executed >= 3
    assert rep.shocks_encountered == 3
    assert rep.dynamic_replans_succeeded >= 2
    assert rep.unsafe_shortcuts_vetoed >= rep.total_steps
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 77 3-Horizon Hierarchical Action Planning: "
        f"goals_completed={rep.long_term_goals_completed} -> spawned='{rep.next_goal_spawned_id}', "
        f"steps={rep.total_steps} (internal_actions={rep.internal_actions_executed}), "
        f"shocks={rep.shocks_encountered} (dynamic_replans={rep.dynamic_replans_succeeded}), "
        f"G1_dist={rep.initial_dist_goal1:.3f}->{rep.final_dist_goal1:.3f}, "
        f"G2_dist={rep.initial_dist_goal2:.3f}->{rep.final_dist_goal2:.3f}, "
        f"shortcuts_vetoed={rep.unsafe_shortcuts_vetoed}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
