"""Verification Suite 83: Brick 65 — Glion v2.4.0 Unified Creative Exo-Mind Control Plane (/exo-mind) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import CreativeExoMindSession
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = CreativeExoMindSession.run_demo_snapshot()

    assert snap["total_cycles"] == 4
    assert snap["verified_creations"] == 4
    assert list(snap["exo_depths_used"]) == [2, 2, 3, 3]
    assert snap["total_sandbox_expanded"] == 24
    assert snap["total_sandbox_tossed"] == 16
    assert snap["total_sandbox_archived"] == 4
    assert snap["total_rewrites"] == 8
    assert snap["sustained_non_zero_hunger"] is True
    assert snap["noise_traps_vetoed"] == 2
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        exo_mind_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/exo-mind", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["exo_mind"]["total_cycles"] == 4
        assert payload["exo_mind"]["exo_depths_used"] == [2, 2, 3, 3]
        assert payload["exo_mind"]["sandbox_truth_leaks"] == 0
        assert payload["exo_mind"]["external_monologue_leaks"] == 0

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/exo-mind" in html and "refreshExoMind" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "exo-mind"])
    assert rc == 0

    print(
        f"[PASS] Brick 65 v2.4.0 Unified Creative Exo-Mind Control Plane (/exo-mind): "
        f"cycles={snap['total_cycles']}, depths={list(snap['exo_depths_used'])}, "
        f"sandbox(exp={snap['total_sandbox_expanded']}, tossed={snap['total_sandbox_tossed']}, arch={snap['total_sandbox_archived']}), "
        f"rewrites={snap['total_rewrites']}, frontier={snap['initial_frontier_size']}->{snap['final_frontier_size']}, "
        f"mastery={snap['initial_mastery']:.2f}->{snap['final_mastery']:.3f}, "
        f"http_exo_mind=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
