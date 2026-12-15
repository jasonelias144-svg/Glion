"""Verification Suite 114: Brick 96 — Glion v3.8.0 Acorn-to-Oak Control Plane (/oak, POST /oak/grow) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import AcornToOakGrowthEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def _post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    oak_snap = AcornToOakGrowthEngine.run_demo_snapshot()
    assert oak_snap["layers_grown"] == 4
    assert oak_snap["oak_amplification_ia_ratio"] > 1.5
    assert oak_snap["simulated_corruption_failover_ok"] is True

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        oak_summary=oak_snap,
    )
    url = server.start()
    try:
        # 1. GET /oak
        payload = _get_json(f"{url}/oak")
        assert payload["model_name"] == "Glion"
        assert payload["oak"]["layers_grown"] == 4
        assert payload["oak"]["upward_assimilations"] == 3
        assert payload["oak"]["simulated_corruption_failover_ok"] is True

        # 2. Live POST /oak/grow
        grown = _post_json(
            f"{url}/oak/grow",
            {"max_shard_bytes": 72 * 1024, "session_id": "live_oak_http"},
        )
        assert grown["model_name"] == "Glion"
        assert grown["oak"]["layers_grown"] == 4
        assert grown["oak"]["total_nodes_created"] == 16
        assert grown["oak"]["shards_created"] >= 3
        assert grown["oak"]["simulated_corruption_failover_ok"] is True
        assert grown["oak"]["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/oak" in html and "refreshOak" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "oak"]) == 0

    print(
        f"[PASS] Brick 96 v3.8.0 Acorn-to-Oak Control Plane (Suite 114): "
        f"oak_get=200 (4 layers, IA_oak={oak_snap['oak_amplification_ia_ratio']:.4f}), "
        f"live_grow=200 (nodes=16, shards={grown['oak']['shards_created']}, failover=True), "
        f"cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
