"""Verification Suite 64: Glion v1.6.0 Live /senses Dashboard Endpoint & CLI --mode senses."""

from __future__ import annotations

import json
import urllib.request

from app import create_server
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    rc = ArenaCliRunner.run_cli(["--mode", "senses"])
    assert rc == 0

    srv = create_server(host="127.0.0.1", port=0)
    url = srv.start()
    try:
        with urllib.request.urlopen(f"{url}/senses", timeout=5) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        sn = payload["senses"]
        assert sn["cortices_active"] == 7
        assert sn["hazard_fused_salience"] >= 0.90
        assert sn["conflict_status"] == "cross_modal_conflict"
        assert sn["conflict_selected_action"] == "verify_telemetry_first"
        assert sn["output_channels_verified"] == 6
        assert sn["all_outputs_deliberated"] is True

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/senses" in html
        assert "senses-body" in html
    finally:
        srv.stop()

    print(
        f"[PASS] Glion v1.6.0 Live /senses & CLI: cortices={sn['cortices_active']}/7 | "
        f"hazard_salience={sn['hazard_fused_salience']:.2f} | conflict={sn['conflict_status']} "
        f"(coherence={sn['conflict_coherence']:.2f}) | outputs={sn['output_channels_verified']}/6"
    )
    print("All Glion v1.6.0 Sensory Dashboard & CLI checks passed.")


if __name__ == "__main__":
    main()
