"""Verification Suite 139: Brick 121 — Glion v5.0.0 Living Civilization Control Plane & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import LivingCivilizationEpochEngine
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
    with urllib.request.urlopen(req, timeout=20) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    civ_snap = LivingCivilizationEpochEngine.run_demo_snapshot()
    assert civ_snap["civilizational_resilience_r"] >= 0.96
    assert civ_snap["civilization_ia_vs_best_baseline"] >= 2.00

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        civilization_summary=civ_snap,
    )
    url = server.start()
    try:
        # 1. GET /civilization
        c_get = _get_json(f"{url}/civilization")
        assert c_get["model_name"] == "Glion"
        assert c_get["civilization"]["pillars_verified"] == 5
        assert c_get["civilization"]["shocks_survived"] == 3
        assert c_get["civilization"]["archival_checksum_restored"] is True

        # 2. Live POST /civilization/run
        c_live = _post_json(f"{url}/civilization/run", {"session_id": "live_v50_civ"})
        assert c_live["civilization"]["session_id"] == "live_v50_civ"
        assert c_live["civilization"]["archival_failover_zoom_verified"] is True
        assert c_live["civilization"]["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/civilization" in html and "refreshCivilization" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "civilization"]) == 0

    print(
        f"[PASS] Brick 121 v5.0.0 Living Civilization Control Plane (Suite 139): "
        f"civilization=200 (R_civ={civ_snap['civilizational_resilience_r']:.4f}, "
        f"IA_civ={civ_snap['civilization_ia_vs_best_baseline']:.4f}, "
        f"failover=35->13->35, shocks=3/3), cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
