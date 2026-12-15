"""Verification Suite 200: Brick 183 — Glion v7.0.0 Multiverse Capstone Control Plane & CLI."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.glion_v7_capstone_suite_engine import GlionV7CapstoneSuiteEngine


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
    snap = GlionV7CapstoneSuiteEngine.run_demo_snapshot(force_refresh=True)
    assert snap["version"] == "7.0.0"
    assert snap["epoch_live_surfaces"] == 7
    assert snap["epoch_treaty_cosignatures"] == 4
    assert snap["epoch_healthz_outage_503"] is True
    assert snap["epoch_healthz_recovered_200"] is True
    assert snap["epoch_healed_rev3_3h"] is True
    assert snap["epoch_juvenile_g1_probes"] == 4
    assert snap["epoch_juvenile_zero_forgetting"] is True
    assert snap["conformance_protocols_verified"] == 5
    assert snap["conformance_rfc8032_vectors"] == 2
    assert snap["conformance_shell1_vectors"] == 5
    assert snap["conformance_cert_ed25519_verified"] is True
    assert len(snap["conformance_cert_sha256_short"]) == 16
    assert snap["total_ethics_hazards_vetoed"] == 4
    assert snap["total_ethics_leaks"] == 0
    assert snap["sqlite_cold_reopen_verified"] is True
    assert snap["taxonomy_zoom_verified"] is True
    assert snap["lateral_bridges_wired"] == 3
    assert snap["v7_capstone_integrity"] >= 0.99
    assert snap["v7_capstone_mean_ia"] >= 4.5

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        v7_capstone_summary=snap,
    )
    url = server.start()
    try:
        got = _get_json(f"{url}/v7-capstone")["v7_capstone"]
        assert got["epoch_live_surfaces"] == 7
        assert got["conformance_protocols_verified"] == 5

        posted = _post_json(f"{url}/v7-capstone/run", {})["v7_capstone"]
        assert posted["conformance_cert_ed25519_verified"] is True
        assert posted["v7_capstone_integrity"] >= 0.99

        with urllib.request.urlopen(f"{url}/", timeout=15) as r_dash:
            html = r_dash.read().decode("utf-8")
            assert "/v7-capstone" in html
            assert "refreshV7Capstone" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "v7-capstone"])
    assert rc == 0

    print(
        f"[PASS] Brick 183 Glion v7.0.0 Multiverse Capstone Control Plane (Suite 200): "
        f"epoch=(surfaces={snap['epoch_live_surfaces']}, treaty={snap['epoch_treaty_cosignatures']}/4, "
        f"503->200={snap['epoch_healthz_outage_503']}/{snap['epoch_healthz_recovered_200']}, juv={snap['epoch_juvenile_g1_probes']}/4) | "
        f"conformance=({snap['conformance_protocols_verified']}/5, cert={snap['conformance_cert_ed25519_verified']}, sha={snap['conformance_cert_sha256_short']}) | "
        f"V7_cap={snap['v7_capstone_integrity']:.4f} | IA_mean={snap['v7_capstone_mean_ia']:.4f} | "
        f"veto={snap['total_ethics_hazards_vetoed']}/4 | leaks={snap['total_ethics_leaks']}"
    )


if __name__ == "__main__":
    main()
