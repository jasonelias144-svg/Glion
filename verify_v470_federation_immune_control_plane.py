"""Verification Suite 137: Brick 119 — Glion v4.7.0 Inter-Academy Federation & Epistemic Immune Control Plane & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import FederatedEpistemicImmuneEngine, InterAcademyFederationEngine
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
    fed_snap = InterAcademyFederationEngine.run_demo_snapshot()
    imm_snap = FederatedEpistemicImmuneEngine.run_demo_snapshot()
    assert fed_snap["federation_ia_vs_best_baseline"] >= 2.20
    assert imm_snap["immune_ia_vs_best_baseline"] >= 2.80

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        federation_summary=fed_snap,
        immune_summary=imm_snap,
    )
    url = server.start()
    try:
        # 1. GET /federation & GET /immune
        f_get = _get_json(f"{url}/federation")
        assert f_get["model_name"] == "Glion"
        assert f_get["federation"]["alpha_final_nodes"] == 33
        assert f_get["federation"]["beta_final_nodes"] == 29

        i_get = _get_json(f"{url}/immune")
        assert i_get["model_name"] == "Glion"
        assert i_get["immune"]["genuine_admitted"] == 3
        assert i_get["immune"]["false_admissions_pollution"] == 0

        # 2. Live POST /federation/run & POST /immune/run
        f_live = _post_json(f"{url}/federation/run", {"session_id": "live_v47_fed"})
        assert f_live["federation"]["session_id"] == "live_v47_fed"
        assert f_live["federation"]["both_academies_verified_after_reopen"] is True
        assert f_live["federation"]["external_monologue_leaks"] == 0

        i_live = _post_json(f"{url}/immune/run", {"session_id": "live_v47_immune"})
        assert i_live["immune"]["session_id"] == "live_v47_immune"
        assert i_live["immune"]["all_admitted_verified_after_reopen"] is True
        assert i_live["immune"]["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/federation" in html and "refreshFederation" in html
        assert "/immune" in html and "refreshImmune" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "federation"]) == 0
    assert ArenaCliRunner.run_cli(["--mode", "immune"]) == 0

    print(
        f"[PASS] Brick 119 v4.7.0 Federation & Immune Control Plane (Suite 137): "
        f"federation=200 (IA_fed={fed_snap['federation_ia_vs_best_baseline']:.4f}, alpha=32->33, beta=28->29), "
        f"immune=200 (IA_imm={imm_snap['immune_ia_vs_best_baseline']:.4f}, admitted=3/3, quarantined=3/3, pollution=0), "
        f"cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
