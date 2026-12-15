"""Verification Suite 177: Brick 160 — Glion v6.3.0 Open-Worlds Multiverse Interop Control Plane & CLI."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.open_worlds_interop_suite_engine import OpenWorldsInteropSuiteEngine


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
    ow_snap = OpenWorldsInteropSuiteEngine.run_demo_snapshot("suite177_preseed")
    assert ow_snap["open_worlds_subsystems_unified"] == 4
    assert ow_snap["protocol_version"] == "WCP/0.4"
    assert ow_snap["open_worlds_integrity_m"] >= 0.99
    assert ow_snap["open_worlds_mean_ia"] >= 3.5
    assert ow_snap["rfc8032_vectors_passed"] == 2
    assert ow_snap["worlds_ed25519_conformant"] == 4
    assert ow_snap["nested_multiverse_federated"] is True
    assert ow_snap["http_gateway_roundtrip_verified"] is True
    assert ow_snap["mass_conserved_exact"] is True
    assert ow_snap["total_ethics_hazards_vetoed"] == 8
    assert ow_snap["total_ethics_leaks"] == 0
    assert ow_snap["sqlite_cold_reopen_verified"] is True
    assert ow_snap["taxonomy_zoom_verified"] is True

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        open_worlds_summary=ow_snap,
    )
    url = server.start()
    try:
        # 1. GET /open-worlds
        ow_get = _get_json(f"{url}/open-worlds")
        assert ow_get["open_worlds"]["open_worlds_subsystems_unified"] == 4
        assert ow_get["open_worlds"]["open_worlds_integrity_m"] >= 0.99
        assert ow_get["open_worlds"]["total_ethics_hazards_vetoed"] == 8
        assert ow_get["open_worlds"]["total_ethics_leaks"] == 0

        # 2. Live POST /open-worlds/run
        ow_live = _post_json(
            f"{url}/open-worlds/run", {"session_id": "live_v63_open_worlds"}
        )
        assert ow_live["open_worlds"]["session_id"] == "live_v63_open_worlds"
        assert ow_live["open_worlds"]["mass_conserved_exact"] is True
        assert ow_live["open_worlds"]["sqlite_cold_reopen_verified"] is True
        assert ow_live["open_worlds"]["total_ethics_leaks"] == 0

        # 3. Dashboard HTML includes /open-worlds card
        with urllib.request.urlopen(f"{url}/", timeout=10) as resp:
            html = resp.read().decode("utf-8")
        assert "/open-worlds" in html and "refreshOpenWorlds" in html
    finally:
        server.stop()

    # 4. CLI --mode open-worlds
    assert ArenaCliRunner.run_cli(["--mode", "open-worlds"]) == 0

    print(
        f"[PASS] Brick 160 v6.3.0 Open-Worlds Multiverse Interop Control Plane (Suite 177): "
        f"open_worlds=200 (proto={ow_snap['protocol_version']}, M_ow={ow_snap['open_worlds_integrity_m']:.4f}, "
        f"IA_mean={ow_snap['open_worlds_mean_ia']:.4f}, rfc8032={ow_snap['rfc8032_vectors_passed']}/2, "
        f"ed_worlds={ow_snap['worlds_ed25519_conformant']}/4, mass_ok={ow_snap['mass_conserved_exact']}, "
        f"veto={ow_snap['total_ethics_hazards_vetoed']}/8, leaks={ow_snap['total_ethics_leaks']}), cli=0"
    )


if __name__ == "__main__":
    main()
