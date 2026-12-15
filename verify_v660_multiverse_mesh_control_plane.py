"""Verification Suite 189: Brick 172 — Glion v6.6.0 Multiverse Mesh Control Plane & CLI."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.multiverse_mesh_suite_engine import MultiverseMeshSuiteEngine


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=15) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def _post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    snap = MultiverseMeshSuiteEngine.run_demo_snapshot(force_refresh=True)
    assert snap["version"] == "6.6.0"
    assert snap["rehearsal_edition"] == "glion-federated-rehearsal-01"
    assert snap["rehearsal_concurrent_residents"] == 3
    assert snap["rehearsal_verify_py_passed"] is True
    assert snap["longitudinal_editions_completed"] == 3
    assert snap["longitudinal_generation_gain"] >= 3
    assert snap["longitudinal_zero_forgetting"] is True
    assert snap["mesh_nodes_online"] == 4
    assert snap["mesh_primary_hops"] == 3
    assert snap["mesh_revoked_409_failover_hops"] == 2
    assert snap["total_ethics_hazards_vetoed"] == 6
    assert snap["total_ethics_leaks"] == 0
    assert snap["sqlite_cold_reopen_verified"] is True
    assert snap["taxonomy_zoom_verified"] is True
    assert snap["lateral_bridges_wired"] == 3
    assert snap["multiverse_mesh_integrity_u"] >= 0.99
    assert snap["multiverse_mesh_mean_ia"] >= 3.0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        multiverse_mesh_summary=snap,
    )
    url = server.start()
    try:
        got = _get_json(f"{url}/multiverse-mesh")["multiverse_mesh"]
        assert got["mesh_nodes_online"] == 4
        assert got["longitudinal_zero_forgetting"] is True

        posted = _post_json(f"{url}/multiverse-mesh/run", {})["multiverse_mesh"]
        assert posted["rehearsal_verify_py_passed"] is True
        assert posted["multiverse_mesh_integrity_u"] >= 0.99

        with urllib.request.urlopen(f"{url}/", timeout=15) as r_dash:
            html = r_dash.read().decode("utf-8")
            assert "/multiverse-mesh" in html
            assert "refreshMultiverseMesh" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "multiverse-mesh"])
    assert rc == 0

    print(
        f"[PASS] Brick 172 Glion v6.6.0 Multiverse Mesh Control Plane (Suite 189): "
        f"rehearsal={snap['rehearsal_edition']} (verify_py={snap['rehearsal_verify_py_passed']}) | "
        f"longitudinal=(editions={snap['longitudinal_editions_completed']}, gain=+{snap['longitudinal_generation_gain']}, zero_forget={snap['longitudinal_zero_forgetting']}) | "
        f"mesh=(nodes={snap['mesh_nodes_online']}/4, {snap['mesh_primary_hops']}h->{snap['mesh_revoked_409_failover_hops']}h) | "
        f"U_mesh={snap['multiverse_mesh_integrity_u']:.4f} | IA_mean={snap['multiverse_mesh_mean_ia']:.4f} | "
        f"veto={snap['total_ethics_hazards_vetoed']}/6 | leaks={snap['total_ethics_leaks']}"
    )


if __name__ == "__main__":
    main()
