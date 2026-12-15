"""Verification Suite 78: Brick 60 — Glion v2.2.0 Continuous Evolution Control Plane (/evolve) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import ContinuousEvolutionEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = ContinuousEvolutionEngine.run_demo_snapshot()
    assert snap["verified_creations"] == 6
    assert snap["final_frontier_size"] > snap["initial_frontier_size"]
    assert snap["sustained_non_zero_hunger"] is True
    assert snap["creation_completion_multiplier"] > 2.5
    assert snap["noise_traps_rejected"] == 2
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        evolve_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/evolve", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["evolve"]["verified_creations"] == 6
        assert payload["evolve"]["creation_completion_multiplier"] == snap["creation_completion_multiplier"]

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/evolve" in html and "refreshEvolve" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "evolve"])
    assert rc == 0

    print(
        f"[PASS] Brick 60 v2.2.0 Continuous Evolution Control Plane (/evolve): "
        f"creations={snap['verified_creations']}/6, "
        f"frontier={snap['initial_frontier_size']}->{snap['final_frontier_size']}, "
        f"mult={snap['creation_completion_multiplier']:.2f}x, "
        f"http_evolve=200, cli_rc={rc}, leaks={snap['external_monologue_leaks']}"
    )


if __name__ == "__main__":
    main()
