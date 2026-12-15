"""Verification Suite 81: Brick 63 — Glion v2.3.0 Creative Cognition Control Plane (/mastery, /sandbox) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import ExpansionContractionEngine, TheoryPracticeMasteryLoop
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    mastery_snap = TheoryPracticeMasteryLoop.run_demo_snapshot()
    sandbox_snap = ExpansionContractionEngine.run_demo_snapshot()

    assert mastery_snap["dominates_unbalanced"] is True
    assert sandbox_snap["zero_survivor"]["all_discarded_honestly"] is True
    assert sandbox_snap["sandbox_truth_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        mastery_summary=mastery_snap,
        sandbox_summary=sandbox_snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/mastery", timeout=5) as resp:
            assert resp.status == 200
            m_payload = json.loads(resp.read().decode("utf-8"))
        assert m_payload["model_name"] == "Glion"
        assert m_payload["mastery"]["alternations"] == mastery_snap["alternations"]

        with urllib.request.urlopen(f"{url}/sandbox", timeout=5) as resp:
            assert resp.status == 200
            s_payload = json.loads(resp.read().decode("utf-8"))
        assert s_payload["model_name"] == "Glion"
        assert s_payload["sandbox"]["productive"]["promoted_primary_count"] == 2
        assert s_payload["sandbox"]["zero_survivor"]["all_discarded_honestly"] is True

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/mastery" in html and "refreshMastery" in html
        assert "/sandbox" in html and "refreshSandbox" in html
    finally:
        server.stop()

    rc_m = ArenaCliRunner.run_cli(["--mode", "mastery"])
    rc_s = ArenaCliRunner.run_cli(["--mode", "sandbox"])
    assert rc_m == 0 and rc_s == 0

    print(
        f"[PASS] Brick 63 v2.3.0 Creative Cognition Control Plane (/mastery & /sandbox): "
        f"mastery={mastery_snap['alternating_final_mastery']:.3f} (alt={mastery_snap['alternations']}), "
        f"sandbox(prod_tossed=75%, zero_tossed=100%), "
        f"http_mastery=200, http_sandbox=200, cli_rc=(0,0), leaks=0"
    )


if __name__ == "__main__":
    main()
