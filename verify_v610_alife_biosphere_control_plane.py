"""Verification Suite 167: Brick 150 — Glion v6.1.0 Artificial Life Biosphere Control Plane & CLI."""
from __future__ import annotations

import json
import urllib.request

from model_avatar.alife_biosphere_engine import ALifeBiosphereEngine
from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer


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
    alife_snap = ALifeBiosphereEngine.run_demo_snapshot("suite167_preseed")
    assert alife_snap["alife_subsystems_unified"] == 5
    assert alife_snap["biosphere_integrity_b"] >= 0.99
    assert alife_snap["biosphere_mean_ia"] >= 1.90
    assert alife_snap["total_ethics_hazards_vetoed"] == 10
    assert alife_snap["total_ethics_leaks"] == 0
    assert alife_snap["sqlite_cold_reopen_verified"] is True
    assert alife_snap["taxonomy_zoom_verified"] is True

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        alife_summary=alife_snap,
    )
    url = server.start()
    try:
        # 1. GET /alife
        a_get = _get_json(f"{url}/alife")
        assert a_get["alife"]["alife_subsystems_unified"] == 5
        assert a_get["alife"]["biosphere_integrity_b"] >= 0.99
        assert a_get["alife"]["total_ethics_hazards_vetoed"] == 10
        assert a_get["alife"]["total_ethics_leaks"] == 0

        # 2. Live POST /alife/run
        a_live = _post_json(f"{url}/alife/run", {"session_id": "live_v61_alife"})
        assert a_live["alife"]["session_id"] == "live_v61_alife"
        assert a_live["alife"]["mullers_ratchet_escaped"] is True
        assert a_live["alife"]["sqlite_cold_reopen_verified"] is True
        assert a_live["alife"]["total_ethics_leaks"] == 0

        # 3. Dashboard HTML includes /alife card
        with urllib.request.urlopen(f"{url}/", timeout=10) as resp:
            html = resp.read().decode("utf-8")
        assert "/alife" in html and "refreshAlife" in html
    finally:
        server.stop()

    # 4. CLI --mode alife
    assert ArenaCliRunner.run_cli(["--mode", "alife"]) == 0

    print(
        f"[PASS] Brick 150 v6.1.0 ALife Biosphere Control Plane (Suite 167): "
        f"alife=200 (B_bio={alife_snap['biosphere_integrity_b']:.4f}, "
        f"IA_mean={alife_snap['biosphere_mean_ia']:.4f}, "
        f"spec_idx={alife_snap['speciation_index']:.4f}, "
        f"holobiont={alife_snap['holobiont_dual_stress_viability']:.4f}, "
        f"veto={alife_snap['total_ethics_hazards_vetoed']}/10, "
        f"leaks={alife_snap['total_ethics_leaks']}), cli=0"
    )


if __name__ == "__main__":
    main()
