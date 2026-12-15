"""Verification Suite 185: Brick 168 — Glion v6.5.0 Wayfarer Resident & Cross-World Control Plane."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.wayfarer_resident_suite_engine import WayfarerResidentSuiteEngine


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
    snap = WayfarerResidentSuiteEngine.run_demo_snapshot(force_refresh=True)
    assert snap["version"] == "6.5.0"
    assert snap["actor_id"] == "glion-resident-01"
    assert snap["rooms_participated"] == 5
    assert snap["hermes_wire_verified"] is True
    assert snap["noticeboard_encounters_verified"] is True
    assert snap["council_unanimous_serving"] is True
    assert snap["http_radio_answered"] == 2
    assert snap["http_conflicts_409_recovered"] >= 1
    assert snap["http_auth_and_role_403_verified"] is True
    assert snap["foley_cut_sealed"] is True
    assert snap["glion_reef_visit_generation"] >= 2
    assert snap["glion_reef_visit_chno_conserved"] is True
    assert snap["world_visits_lease_expiry_verified"] is True
    assert snap["total_ethics_hazards_vetoed"] == 6
    assert snap["total_ethics_leaks"] == 0
    assert snap["sqlite_cold_reopen_verified"] is True
    assert snap["taxonomy_zoom_verified"] is True
    assert snap["lateral_bridges_wired"] == 3
    assert snap["resident_suite_integrity_r"] >= 0.99
    assert snap["resident_suite_mean_ia"] >= 2.0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        wayfarer_resident_summary=snap,
    )
    url = server.start()
    try:
        got = _get_json(f"{url}/wayfarer-resident")["wayfarer_resident"]
        assert got["actor_id"] == "glion-resident-01"
        assert got["foley_cut_sealed"] is True

        posted = _post_json(f"{url}/wayfarer-resident/run", {})["wayfarer_resident"]
        assert posted["http_auth_and_role_403_verified"] is True
        assert posted["resident_suite_integrity_r"] >= 0.99

        with urllib.request.urlopen(f"{url}/", timeout=15) as r_dash:
            html = r_dash.read().decode("utf-8")
            assert "/wayfarer-resident" in html
            assert "refreshWayfarerResident" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "wayfarer-resident"])
    assert rc == 0

    print(
        f"[PASS] Brick 168 Glion v6.5.0 Wayfarer Resident & Cross-World Control Plane (Suite 185): "
        f"actor={snap['actor_id']} | rooms={snap['rooms_participated']}/5 | radio={snap['http_radio_answered']}/2 | "
        f"409_rec={snap['http_conflicts_409_recovered']} | foley_sealed={snap['foley_cut_sealed']} | "
        f"reef_gen={snap['glion_reef_visit_generation']} | R_wf={snap['resident_suite_integrity_r']:.4f} | "
        f"IA_mean={snap['resident_suite_mean_ia']:.4f} | veto={snap['total_ethics_hazards_vetoed']}/6 | leaks={snap['total_ethics_leaks']}"
    )


if __name__ == "__main__":
    main()
