"""Verification Suite 89: Brick 71 — Glion v2.7.0 Multi-Creator Creative Ensemble Control Plane (/ensemble) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import CreativeEnsembleEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = CreativeEnsembleEngine.run_demo_snapshot()
    assert snap["members_admitted"] == 3
    assert snap["forged_member_blocked"] is True
    assert snap["ensemble_nsw"] > snap["best_dictator_nsw"]
    assert snap["ensemble_ia_ratio"] > 1.0
    assert snap["rawlsian_floor_improved"] is True
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        ensemble_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/ensemble", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["ensemble"]["members_admitted"] == 3
        assert payload["ensemble"]["ensemble_ia_ratio"] == snap["ensemble_ia_ratio"]
        assert payload["ensemble"]["sandbox_truth_leaks"] == 0
        assert payload["ensemble"]["external_monologue_leaks"] == 0

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/ensemble" in html and "refreshEnsemble" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "ensemble"])
    assert rc == 0

    print(
        f"[PASS] Brick 71 v2.7.0 Multi-Creator Creative Ensemble Control Plane (/ensemble): "
        f"members={snap['members_admitted']}, forged_blocked={snap['forged_member_blocked']}, "
        f"NSW={snap['ensemble_nsw']:.4f} vs best_dict={snap['best_dictator_nsw']:.4f} (IA_ens={snap['ensemble_ia_ratio']:.4f}), "
        f"floor={snap['worst_dictator_rawlsian_floor']:.4f}->{snap['ensemble_rawlsian_floor']:.4f}, "
        f"http_ensemble=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
