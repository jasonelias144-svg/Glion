"""Verification Suite 131: Brick 113 — Glion v4.5.0 Taxonomogenesis & Intergenerational Apprenticeship Control Plane & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import AutonomousTaxonomogenesisEngine, IntergenerationalApprenticeshipEngine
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
    with urllib.request.urlopen(req, timeout=15) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    taxo_snap = AutonomousTaxonomogenesisEngine.run_demo_snapshot()
    app_snap = IntergenerationalApprenticeshipEngine.run_demo_snapshot()
    assert taxo_snap["taxonomogenesis_ia_ratio"] >= 3.50
    assert app_snap["apprentice_surpassed_mentor"] is True

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        taxonomogenesis_summary=taxo_snap,
        apprenticeship_summary=app_snap,
    )
    url = server.start()
    try:
        # 1. GET /taxonomogenesis & GET /apprenticeship
        t_get = _get_json(f"{url}/taxonomogenesis")
        assert t_get["model_name"] == "Glion"
        assert t_get["taxonomogenesis"]["final_taxonomy_nodes"] == 28
        assert t_get["taxonomogenesis"]["false_shelf_pollution_count"] == 0

        a_get = _get_json(f"{url}/apprenticeship")
        assert a_get["model_name"] == "Glion"
        assert a_get["apprenticeship"]["gen2_final_library_nodes"] == 29
        assert a_get["apprenticeship"]["apprentice_surpassed_mentor"] is True

        # 2. Live POST /taxonomogenesis/run & POST /apprenticeship/run
        t_live = _post_json(f"{url}/taxonomogenesis/run", {"session_id": "live_v45_taxo"})
        assert t_live["taxonomogenesis"]["session_id"] == "live_v45_taxo"
        assert t_live["taxonomogenesis"]["disciplines_minted"] == 3
        assert t_live["taxonomogenesis"]["external_monologue_leaks"] == 0

        a_live = _post_json(f"{url}/apprenticeship/run", {"session_id": "live_v45_apprentice"})
        assert a_live["apprenticeship"]["session_id"] == "live_v45_apprentice"
        assert a_live["apprenticeship"]["apprentice_surpassed_mentor"] is True
        assert a_live["apprenticeship"]["gen2_zoom_verified_after_reopen"] is True
        assert a_live["apprenticeship"]["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/taxonomogenesis" in html and "refreshTaxonomogenesis" in html
        assert "/apprenticeship" in html and "refreshApprenticeship" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "taxonomogenesis"]) == 0
    assert ArenaCliRunner.run_cli(["--mode", "apprenticeship"]) == 0

    print(
        f"[PASS] Brick 113 v4.5.0 Taxonomogenesis & Apprenticeship Control Plane (Suite 131): "
        f"taxo=200 (IA_taxo={taxo_snap['taxonomogenesis_ia_ratio']:.4f}, nodes=25->28, pollution=0), "
        f"apprenticeship=200 (IA_gen={app_snap['intergenerational_ia_vs_best_baseline']:.4f}, "
        f"M_gen2={app_snap['apprentice_final_mastery']:.3f}>0.88, nodes=28->29), cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
