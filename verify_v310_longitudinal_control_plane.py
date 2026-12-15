"""Verification Suite 98: Brick 80 — Glion v3.1.0 7-Day Longitudinal Control Plane (/longitudinal) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import LongitudinalEvolutionEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = LongitudinalEvolutionEngine.run_demo_snapshot()
    assert snap["total_days"] == 7
    assert snap["total_hours_simulated"] == 168
    assert snap["long_term_goals_completed"] == 3
    assert snap["mastery_monotonic"] is True
    assert snap["nights_adenosine_cleared"] == 7
    assert snap["burnout_days"] == 0
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        longitudinal_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/longitudinal", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["longitudinal"]["total_days"] == 7
        assert payload["longitudinal"]["long_term_goals_completed"] == 3
        assert payload["longitudinal"]["sandbox_truth_leaks"] == 0
        assert payload["longitudinal"]["external_monologue_leaks"] == 0

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/longitudinal" in html and "refreshLongitudinal" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "longitudinal"])
    assert rc == 0

    print(
        f"[PASS] Brick 80 v3.1.0 7-Day Longitudinal Control Plane (/longitudinal): "
        f"days={snap['total_days']} ({snap['total_hours_simulated']}h), "
        f"goals={snap['long_term_goals_completed']}->{snap['next_goal_spawned_id']}, "
        f"mastery={snap['mastery_day1']:.3f}->{snap['mastery_day7']:.3f}, "
        f"nights_cleared={snap['nights_adenosine_cleared']}/7, burnout={snap['burnout_days']}, "
        f"http_longitudinal=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
