"""Verification Suite 76: Brick 58 — Glion v2.1.0 Exo-Intelligence Control Plane (/exo) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import ExoIntelligenceGovernor
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = ExoIntelligenceGovernor.run_demo_snapshot()
    assert snap["dominates_all_static"] is True
    assert snap["gain_over_best_static_pct"] > 0.0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        exo_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/exo", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["exo"]["adaptive_total_net"] == snap["adaptive_total_net"]
        assert payload["exo"]["dominates_all_static"] is True

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/exo" in html and "refreshExo" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "exo"])
    assert rc == 0

    print(
        f"[PASS] Brick 58 v2.1.0 Exo-Intelligence Control Plane (/exo): "
        f"adaptive_net={snap['adaptive_total_net']:.3f}, "
        f"gain=+{snap['gain_over_best_static_pct']:.2f}%, "
        f"http_exo=200, cli_rc={rc}, leaks={snap['external_monologue_leaks']}"
    )


if __name__ == "__main__":
    main()
