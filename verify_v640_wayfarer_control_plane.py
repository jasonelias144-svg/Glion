"""Verification Suite 181: Brick 164 — Glion v6.4.0 Wayfarer Commons Control Plane & CLI."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.wayfarer_integration_suite_engine import WayfarerIntegrationSuiteEngine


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
    snap = WayfarerIntegrationSuiteEngine.run_demo_snapshot(force_refresh=True)
    assert snap["version"] == "6.4.0"
    assert snap["room_template"] == "glion-biome-reef@1"
    assert snap["shell_protocol_version"] == "open-worlds.shell/1"
    assert snap["archive_schema_version"] == "wayfarer-commons-observed-edition/v1"
    assert snap["official_shell_vectors_verified"] == 5
    assert snap["dodecahedron_faces"] == 12
    assert snap["templates_patch_verified"] is True
    assert snap["soak_bins_observed"] == 24
    assert snap["soak_bins_scheduled"] == 24
    assert snap["soak_reef_generation"] >= 10
    assert snap["soak_verify_py_passed"] is True
    assert snap["elemental_chno_conserved"] is True
    assert snap["sqlite_replay_exact"] is True
    assert snap["total_ethics_hazards_vetoed"] == 6
    assert snap["total_ethics_leaks"] == 0
    assert snap["sqlite_cold_reopen_verified"] is True
    assert snap["taxonomy_zoom_verified"] is True
    assert snap["lateral_bridges_wired"] == 3
    assert snap["wayfarer_integrity_w"] >= 0.99
    assert snap["wayfarer_mean_ia"] >= 2.0

    # Live HTTP Control Plane verification
    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        wayfarer_summary=snap,
    )
    url = server.start()
    try:
        got = _get_json(f"{url}/wayfarer")["wayfarer"]
        assert got["room_template"] == "glion-biome-reef@1"
        assert got["official_shell_vectors_verified"] == 5

        posted = _post_json(f"{url}/wayfarer/run", {})["wayfarer"]
        assert posted["soak_verify_py_passed"] is True
        assert posted["wayfarer_integrity_w"] >= 0.99

        with urllib.request.urlopen(f"{url}/", timeout=15) as r_dash:
            html = r_dash.read().decode("utf-8")
            assert "/wayfarer" in html
            assert "refreshWayfarer" in html
    finally:
        server.stop()

    # CLI mode verification
    rc = ArenaCliRunner.run_cli(["--mode", "wayfarer"])
    assert rc == 0

    print(
        f"[PASS] Brick 164 Glion v6.4.0 Wayfarer Commons Control Plane (Suite 181): "
        f"room={snap['room_template']} | shell={snap['shell_protocol_version']} ({snap['official_shell_vectors_verified']}/5) | "
        f"soak={snap['soak_bins_observed']}/{snap['soak_bins_scheduled']} (gen={snap['soak_reef_generation']}, verify_py={snap['soak_verify_py_passed']}) | "
        f"W_int={snap['wayfarer_integrity_w']:.4f} | IA_mean={snap['wayfarer_mean_ia']:.4f} | "
        f"veto={snap['total_ethics_hazards_vetoed']}/6 | leaks={snap['total_ethics_leaks']}"
    )


if __name__ == "__main__":
    main()
