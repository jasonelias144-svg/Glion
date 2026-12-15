"""Verification Suite 193: Brick 176 — Glion v6.7.0 Wayfarer Ops & Resilience Control Plane & CLI."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.wayfarer_ops_resilience_suite_engine import WayfarerOpsResilienceSuiteEngine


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
    snap = WayfarerOpsResilienceSuiteEngine.run_demo_snapshot(force_refresh=True)
    assert snap["version"] == "6.7.0"
    assert snap["byzantine_faults_survived"] == 5
    assert snap["byzantine_partition_failover_hops"] == 2
    assert snap["byzantine_healed_primary_hops"] == 3
    assert snap["ops_artifacts_generated"] == 3
    assert snap["ops_healthz_503_on_outage"] is True
    assert snap["ops_healthz_200_recovered"] is True
    assert snap["ops_metrics_prometheus_verified"] is True
    assert snap["dr_pre_disaster_revision"] == 5
    assert snap["dr_pre_disaster_generation"] == 2
    assert snap["dr_replay_sha256_bit_identical"] is True
    assert snap["dr_gen1_retired_409"] is True
    assert snap["dr_gen2_seam_rebound_302"] is True
    assert snap["total_ethics_hazards_vetoed"] == 6
    assert snap["total_ethics_leaks"] == 0
    assert snap["sqlite_cold_reopen_verified"] is True
    assert snap["taxonomy_zoom_verified"] is True
    assert snap["lateral_bridges_wired"] == 3
    assert snap["ops_resilience_integrity_p"] >= 0.99
    assert snap["ops_resilience_mean_ia"] >= 3.5

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        wayfarer_ops_summary=snap,
    )
    url = server.start()
    try:
        got = _get_json(f"{url}/wayfarer-ops")["wayfarer_ops"]
        assert got["byzantine_faults_survived"] == 5
        assert got["dr_replay_sha256_bit_identical"] is True

        posted = _post_json(f"{url}/wayfarer-ops/run", {})["wayfarer_ops"]
        assert posted["ops_healthz_503_on_outage"] is True
        assert posted["ops_resilience_integrity_p"] >= 0.99

        with urllib.request.urlopen(f"{url}/", timeout=15) as r_dash:
            html = r_dash.read().decode("utf-8")
            assert "/wayfarer-ops" in html
            assert "refreshWayfarerOps" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "wayfarer-ops"])
    assert rc == 0

    print(
        f"[PASS] Brick 176 Glion v6.7.0 Wayfarer Ops & Resilience Control Plane (Suite 193): "
        f"byzantine={snap['byzantine_faults_survived']}/5 ({snap['byzantine_partition_failover_hops']}h->{snap['byzantine_healed_primary_hops']}h) | "
        f"ops=(artifacts={snap['ops_artifacts_generated']}, 503={snap['ops_healthz_503_on_outage']}, rec={snap['ops_healthz_200_recovered']}) | "
        f"dr=(rev={snap['dr_pre_disaster_revision']}, exact={snap['dr_replay_sha256_bit_identical']}, gen2_302={snap['dr_gen2_seam_rebound_302']}) | "
        f"P_ops={snap['ops_resilience_integrity_p']:.4f} | IA_mean={snap['ops_resilience_mean_ia']:.4f} | "
        f"veto={snap['total_ethics_hazards_vetoed']}/6 | leaks={snap['total_ethics_leaks']}"
    )


if __name__ == "__main__":
    main()
