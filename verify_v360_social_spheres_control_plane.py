"""Verification Suite 108: Brick 90 — Glion v3.6.0 Multi-Sphere Social Control Plane (/social-spheres, POST /social-spheres/rendezvous) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import MultiSphereSocialWorld
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def _post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    snap = MultiSphereSocialWorld.run_demo_snapshot()
    assert snap["peer_count"] == 3
    assert snap["mean_optical_decode_accuracy"] == 1.0
    assert snap["total_spoofed_vetoed"] >= 5
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        social_spheres_summary=snap,
    )
    url = server.start()
    try:
        # 1. GET /social-spheres
        with urllib.request.urlopen(f"{url}/social-spheres", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["social_spheres"]["mean_optical_decode_accuracy"] == 1.0

        # 2. Live POST /social-spheres/rendezvous in reading_library (face 2 = library_indigo)
        rdv = _post_json(
            f"{url}/social-spheres/rendezvous",
            {"location_id": "reading_library", "target_face": 2},
        )
        assert rdv["location_id"] == "reading_library"
        assert rdv["target_face"] == 2
        assert rdv["resonance"] > 0.98
        assert rdv["optical_decode_accuracy"] == 1.0
        assert rdv["spoofed_signals_vetoed"] >= 1
        assert rdv["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/social-spheres" in html and "refreshSocialSpheres" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "social-spheres"])
    assert rc == 0

    print(
        f"[PASS] Brick 90 v3.6.0 Multi-Sphere Social Control Plane (Suite 108): "
        f"http_get=200 (peers=3, decode=100%), "
        f"live_library_rendezvous=200 (rho={rdv['resonance']:.4f}, hex={list(rdv['peer_hex_colors'].values())[0]}, vetoed={rdv['spoofed_signals_vetoed']}), "
        f"cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
