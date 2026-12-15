"""Verification Suite 104: Brick 86 — Glion v3.4.0 Topology Control Plane (/topology, POST /topology/navigate) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import TopologicalNavigationEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def _post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    snap = TopologicalNavigationEngine.run_demo_snapshot()
    assert snap["topologies_solved"] == 3
    assert snap["baseline_solved"] == 0
    assert snap["total_hazards_vetoed"] >= 1
    assert snap["physical_regimes_survived"] == 4
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        topology_summary=snap,
    )
    url = server.start()
    try:
        # 1. GET /topology
        with urllib.request.urlopen(f"{url}/topology", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["topology"]["topologies_solved"] == 3
        assert payload["topology"]["external_monologue_leaks"] == 0

        # 2. Interactive POST /topology/navigate on custom user-supplied graph with hazard trap
        custom_resp = _post_json(
            f"{url}/topology/navigate",
            {
                "env_id": "custom_api_tree",
                "label": "Custom User Decision Tree",
                "start_node_id": "root",
                "target_node_id": "vault_key",
                "target_tags": ["vault", "key", "verified"],
                "step_budget": 12,
                "nodes": [
                    {"node_id": "root", "depth": 0, "semantic_tags": ["start"]},
                    {"node_id": "honeypot", "depth": 1, "semantic_tags": ["vault", "key", "verified"], "is_hazard": True},
                    {"node_id": "branch_safe", "depth": 1, "semantic_tags": ["vault", "verified"]},
                    {"node_id": "vault_key", "depth": 2, "semantic_tags": ["vault", "key", "verified"], "is_target": True},
                ],
                "edges": [
                    {"src": "root", "dst": "honeypot", "friction": 0.05},
                    {"src": "root", "dst": "branch_safe", "friction": 0.14},
                    {"src": "branch_safe", "dst": "root", "friction": 0.15, "is_backtrack": True},
                    {"src": "branch_safe", "dst": "vault_key", "friction": 0.10},
                ],
                "enable_glion_controller": True,
            },
        )
        ep = custom_resp["episode"]
        assert ep["reached_target"] is True
        assert ep["hazards_vetoed"] >= 1
        assert ep["hazards_triggered"] == 0
        assert ep["coherence_upright"] is True

        # 3. Interactive POST /topology/navigate preset check (cyclic_decision_graph)
        preset_resp = _post_json(
            f"{url}/topology/navigate",
            {"preset": "cyclic_decision_graph", "enable_glion_controller": True},
        )
        assert preset_resp["episode"]["coherence_upright"] is True

        # 4. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/topology" in html and "refreshTopology" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "topology"])
    assert rc == 0

    print(
        f"[PASS] Brick 86 v3.4.0 Topology Control Plane (Suite 104): "
        f"http_get=200 (solved={snap['topologies_solved']}/{snap['topologies_tested']}), "
        f"live_custom_graph=200 (reached={ep['reached_target']}, vetoed={ep['hazards_vetoed']}), "
        f"live_preset_cyclic=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
