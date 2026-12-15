"""Verification Suite 94: Brick 76 — Glion v2.9.0 Circadian Master Orchestrator Control Plane (/circadian) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import CircadianOrchestrator
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = CircadianOrchestrator.run_demo_snapshot()
    assert snap["total_epochs"] == 8
    assert snap["unique_bands_dispatched"] == 5
    assert snap["unique_subsystems_dispatched"] == 5
    assert snap["adenosine_cleared_pct"] >= 70.0
    assert snap["burnout_prevented"] is True
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        circadian_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/circadian", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["circadian"]["unique_bands_dispatched"] == 5
        assert payload["circadian"]["unique_subsystems_dispatched"] == 5
        assert payload["circadian"]["sandbox_truth_leaks"] == 0
        assert payload["circadian"]["external_monologue_leaks"] == 0

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/circadian" in html and "refreshCircadian" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "circadian"])
    assert rc == 0

    print(
        f"[PASS] Brick 76 v2.9.0 Circadian Master Orchestrator Control Plane (/circadian): "
        f"epochs={snap['total_epochs']}, bands={snap['unique_bands_dispatched']}/5, "
        f"subsystems={snap['unique_subsystems_dispatched']}/5, "
        f"adenosine=-{snap['adenosine_cleared_pct']:.1f}%, "
        f"mastery={snap['mastery_start']:.2f}->{snap['mastery_end']:.3f}, "
        f"http_circadian=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
