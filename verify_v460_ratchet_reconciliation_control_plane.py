"""Verification Suite 134: Brick 116 — Glion v4.6.0 Cultural Ratchet & Constitutional Reconciliation Control Plane & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import CulturalRatchetAcademyEngine, EpistemicSchismReconciliationEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=5) as resp:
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
    with urllib.request.urlopen(req, timeout=15) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    ratchet_snap = CulturalRatchetAcademyEngine.run_demo_snapshot()
    recon_snap = EpistemicSchismReconciliationEngine.run_demo_snapshot()
    assert ratchet_snap["ratchet_ia_vs_best_baseline"] >= 1.80
    assert recon_snap["reconciliation_ia_vs_best_baseline"] >= 1.80

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        ratchet_summary=ratchet_snap,
        reconciliation_summary=recon_snap,
    )
    url = server.start()
    try:
        # 1. GET /ratchet & GET /reconciliation
        r_get = _get_json(f"{url}/ratchet")
        assert r_get["model_name"] == "Glion"
        assert r_get["ratchet"]["final_library_nodes"] == 31
        assert r_get["ratchet"]["strict_monotonic_ratchet"] is True

        c_get = _get_json(f"{url}/reconciliation")
        assert c_get["model_name"] == "Glion"
        assert c_get["reconciliation"]["final_library_nodes"] == 32
        assert c_get["reconciliation"]["constructive_plurality_preserved"] is True

        # 2. Live POST /ratchet/run & POST /reconciliation/run
        r_live = _post_json(f"{url}/ratchet/run", {"session_id": "live_v46_ratchet"})
        assert r_live["ratchet"]["session_id"] == "live_v46_ratchet"
        assert r_live["ratchet"]["all_generations_zoom_verified_after_reopen"] is True
        assert r_live["ratchet"]["external_monologue_leaks"] == 0

        c_live = _post_json(f"{url}/reconciliation/run", {"session_id": "live_v46_recon"})
        assert c_live["reconciliation"]["session_id"] == "live_v46_recon"
        assert c_live["reconciliation"]["both_schools_verified_amendment_after_reopen"] is True
        assert c_live["reconciliation"]["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/ratchet" in html and "refreshRatchet" in html
        assert "/reconciliation" in html and "refreshReconciliation" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "ratchet"]) == 0
    assert ArenaCliRunner.run_cli(["--mode", "reconciliation"]) == 0

    print(
        f"[PASS] Brick 116 v4.6.0 Ratchet & Reconciliation Control Plane (Suite 134): "
        f"ratchet=200 (IA_ratchet={ratchet_snap['ratchet_ia_vs_best_baseline']:.4f}, nodes=28->31, "
        f"rev_uplift=+{ratchet_snap['mean_elder_reverse_uplift']:.4f}), "
        f"reconciliation=200 (IA_recon={recon_snap['reconciliation_ia_vs_best_baseline']:.4f}, "
        f"nodes=31->32, P_min={recon_snap['final_minority_voice_preservation']:.2f}), cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
