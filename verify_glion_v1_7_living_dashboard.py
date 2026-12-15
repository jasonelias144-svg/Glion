"""Verification Suite 66: Glion v1.7.0 Live /living Dashboard Endpoint & CLI --mode living."""

from __future__ import annotations

import json
import urllib.request

from app import create_server
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    rc = ArenaCliRunner.run_cli(["--mode", "living"])
    assert rc == 0

    srv = create_server(host="127.0.0.1", port=0)
    url = srv.start()
    try:
        with urllib.request.urlopen(f"{url}/living", timeout=5) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        lv = payload["living"]
        assert lv["total_ticks"] == 6
        assert len(lv["unique_modalities_sensed"]) == 7
        assert lv["total_impulses_vetoed"] == 6
        assert lv["conflicts_caught"] >= 1
        assert lv["autonomous_sleep_cycles"] >= 1
        assert lv["archetypes_formed"] >= 1
        assert lv["all_outputs_verified"] is True
        assert lv["external_monologue_leaks"] == 0

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/living" in html
        assert "living-body" in html
    finally:
        srv.stop()

    print(
        f"[PASS] Glion v1.7.0 Live /living & CLI: ticks={lv['total_ticks']} | "
        f"modalities={len(lv['unique_modalities_sensed'])}/7 | vetoed={lv['total_impulses_vetoed']}/6 | "
        f"auto_sleeps={lv['autonomous_sleep_cycles']} (archetypes={lv['archetypes_formed']}) | "
        f"verified={lv['all_outputs_verified']}"
    )
    print("All Glion v1.7.0 Living Organism Dashboard & CLI checks passed.")


if __name__ == "__main__":
    main()
