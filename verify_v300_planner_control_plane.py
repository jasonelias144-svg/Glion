"""Verification Suite 96: Brick 78 — Glion v3.0.0 Grand Release Control Plane (/planner) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import HierarchicalActionPlanner
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = HierarchicalActionPlanner.run_demo_snapshot()
    assert snap["long_term_goals_completed"] == 2
    assert snap["next_goal_spawned_id"] == "ltg_3_cross_civilization_synthesis"
    assert snap["dynamic_replans_succeeded"] >= 2
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        planner_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/planner", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["planner"]["long_term_goals_completed"] == 2
        assert payload["planner"]["next_goal_spawned_id"] == "ltg_3_cross_civilization_synthesis"
        assert payload["planner"]["sandbox_truth_leaks"] == 0
        assert payload["planner"]["external_monologue_leaks"] == 0

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/planner" in html and "refreshPlanner" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "planner"])
    assert rc == 0

    print(
        f"[PASS] Brick 78 v3.0.0 Hierarchical Action Planner Control Plane (/planner): "
        f"goals={snap['long_term_goals_completed']}->{snap['next_goal_spawned_id']}, "
        f"steps={snap['total_steps']} (internal={snap['internal_actions_executed']}), "
        f"replans={snap['dynamic_replans_succeeded']}, vetoed={snap['unsafe_shortcuts_vetoed']}, "
        f"http_planner=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
