"""Verification Suite 172: Brick 155 — Glion v6.2.0 Simulation Environment Suite Control Plane & CLI."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.sim_worlds_suite_engine import SimulationWorldsSuiteEngine


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=15) as resp:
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
    with urllib.request.urlopen(req, timeout=30) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    sw_snap = SimulationWorldsSuiteEngine.run_demo_snapshot("suite172_preseed")
    assert sw_snap["sim_world_subsystems_unified"] == 4
    assert sw_snap["sim_worlds_integrity_e"] >= 0.99
    assert sw_snap["sim_worlds_mean_ia"] >= 1.85
    assert sw_snap["catastrophe_island_rescued"] is True
    assert sw_snap["poet_stepping_stone_advantage"] >= 0.08
    assert sw_snap["total_ethics_hazards_vetoed"] == 8
    assert sw_snap["total_ethics_leaks"] == 0
    assert sw_snap["sqlite_cold_reopen_verified"] is True
    assert sw_snap["taxonomy_zoom_verified"] is True

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        sim_worlds_summary=sw_snap,
    )
    url = server.start()
    try:
        # 1. GET /sim-worlds
        w_get = _get_json(f"{url}/sim-worlds")
        assert w_get["sim_worlds"]["sim_world_subsystems_unified"] == 4
        assert w_get["sim_worlds"]["sim_worlds_integrity_e"] >= 0.99
        assert w_get["sim_worlds"]["total_ethics_hazards_vetoed"] == 8
        assert w_get["sim_worlds"]["total_ethics_leaks"] == 0

        # 2. Live POST /sim-worlds/run
        w_live = _post_json(
            f"{url}/sim-worlds/run", {"session_id": "live_v62_sim_worlds"}
        )
        assert w_live["sim_worlds"]["session_id"] == "live_v62_sim_worlds"
        assert w_live["sim_worlds"]["catastrophe_island_rescued"] is True
        assert w_live["sim_worlds"]["sqlite_cold_reopen_verified"] is True
        assert w_live["sim_worlds"]["total_ethics_leaks"] == 0

        # 3. Dashboard HTML includes /sim-worlds card
        with urllib.request.urlopen(f"{url}/", timeout=10) as resp:
            html = resp.read().decode("utf-8")
        assert "/sim-worlds" in html and "refreshSimWorlds" in html
    finally:
        server.stop()

    # 4. CLI --mode sim-worlds
    assert ArenaCliRunner.run_cli(["--mode", "sim-worlds"]) == 0

    print(
        f"[PASS] Brick 155 v6.2.0 Simulation Worlds Control Plane (Suite 172): "
        f"sim_worlds=200 (E_sim={sw_snap['sim_worlds_integrity_e']:.4f}, "
        f"IA_mean={sw_snap['sim_worlds_mean_ia']:.4f}, "
        f"local_gain=+{sw_snap['local_adaptation_gain']:.4f}, "
        f"poet_gain=+{sw_snap['poet_stepping_stone_advantage']:.4f}, "
        f"veto={sw_snap['total_ethics_hazards_vetoed']}/8, "
        f"leaks={sw_snap['total_ethics_leaks']}), cli=0"
    )


if __name__ == "__main__":
    main()
