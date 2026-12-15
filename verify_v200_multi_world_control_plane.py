"""Verification Suite 73: Brick 55 — Glion v2.0.0 Multi-World Control Plane (/worlds) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import WorldPortalRouter
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = WorldPortalRouter.run_demo_snapshot()
    assert len(snap["worlds_visited"]) == 3
    assert snap["total_transits"] == 2
    assert snap["total_steps"] == 7
    assert snap["transfer_positive"] is True
    assert snap["cross_world_transfer_ratio"] > 1.0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        worlds_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/worlds", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["worlds"]["cross_world_transfer_ratio"] == snap["cross_world_transfer_ratio"]
        assert len(payload["worlds"]["transits"]) == 2

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/worlds" in html and "refreshWorlds" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "multi-world"])
    assert rc == 0

    print(
        f"[PASS] Brick 55 v2.0.0 Multi-World Control Plane (/worlds): "
        f"worlds={len(snap['worlds_visited'])}/3, transits={snap['total_transits']}, "
        f"transfer_ratio={snap['cross_world_transfer_ratio']:.4f}, "
        f"http_worlds=200, cli_rc={rc}, leaks={snap['external_monologue_leaks']}"
    )


if __name__ == "__main__":
    main()
