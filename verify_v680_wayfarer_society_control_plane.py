"""Verification Suite 197: Brick 180 — Glion v6.8.0 Wayfarer Society Control Plane & CLI."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.wayfarer_society_suite_engine import WayfarerSocietySuiteEngine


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
    snap = WayfarerSocietySuiteEngine.run_demo_snapshot(force_refresh=True)
    assert snap["version"] == "6.8.0"
    assert snap["coevolution_organisms"] == 3
    assert snap["coevolution_hybrids"] == 6
    assert snap["coevolution_fitness_gain"] >= 0.45
    assert snap["coevolution_monoculture_blocked"] is True
    assert snap["treaty_sovereign_worlds"] == 3
    assert snap["treaty_coercive_vetoed"] is True
    assert snap["treaty_v3_cosignatures"] == 3
    assert snap["treaty_hash_chain_verified"] is True
    assert snap["lineage_poisoned_rejected"] is True
    assert snap["lineage_cold_reopen_verified"] is True
    assert snap["lineage_probes_passed"] == 4
    assert snap["lineage_mastery_gain"] >= 0.70
    assert snap["lineage_zero_forgetting"] is True
    assert snap["total_ethics_hazards_vetoed"] == 6
    assert snap["total_ethics_leaks"] == 0
    assert snap["sqlite_cold_reopen_verified"] is True
    assert snap["taxonomy_zoom_verified"] is True
    assert snap["lateral_bridges_wired"] == 3
    assert snap["society_suite_integrity_s"] >= 0.99
    assert snap["society_suite_mean_ia"] >= 3.5

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        wayfarer_society_summary=snap,
    )
    url = server.start()
    try:
        got = _get_json(f"{url}/wayfarer-society")["wayfarer_society"]
        assert got["coevolution_hybrids"] == 6
        assert got["treaty_v3_cosignatures"] == 3

        posted = _post_json(f"{url}/wayfarer-society/run", {})["wayfarer_society"]
        assert posted["lineage_zero_forgetting"] is True
        assert posted["society_suite_integrity_s"] >= 0.99

        with urllib.request.urlopen(f"{url}/", timeout=15) as r_dash:
            html = r_dash.read().decode("utf-8")
            assert "/wayfarer-society" in html
            assert "refreshWayfarerSociety" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "wayfarer-society"])
    assert rc == 0

    print(
        f"[PASS] Brick 180 Glion v6.8.0 Wayfarer Society Control Plane (Suite 197): "
        f"coev=(orgs={snap['coevolution_organisms']}, hybrids={snap['coevolution_hybrids']}, gain=+{snap['coevolution_fitness_gain']:.4f}) | "
        f"treaty=(worlds={snap['treaty_sovereign_worlds']}, v3_cosigs={snap['treaty_v3_cosignatures']}/3, chain={snap['treaty_hash_chain_verified']}) | "
        f"lineage=(probes={snap['lineage_probes_passed']}/4, gain=+{snap['lineage_mastery_gain']:.4f}, zero_forget={snap['lineage_zero_forgetting']}) | "
        f"S_soc={snap['society_suite_integrity_s']:.4f} | IA_mean={snap['society_suite_mean_ia']:.4f} | "
        f"veto={snap['total_ethics_hazards_vetoed']}/6 | leaks={snap['total_ethics_leaks']}"
    )


if __name__ == "__main__":
    main()
