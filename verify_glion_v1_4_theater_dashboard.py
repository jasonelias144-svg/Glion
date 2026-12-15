"""Verification Suite 57: Glion v1.4.0 Live /theater Dashboard Endpoint & CLI --mode theater."""

from __future__ import annotations

import json
import urllib.request

from app import create_server
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    rc = ArenaCliRunner.run_cli(["--mode", "theater"])
    assert rc == 0

    srv = create_server(host="127.0.0.1", port=0)
    url = srv.start()
    try:
        with urllib.request.urlopen(f"{url}/theater", timeout=5) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        th = payload["theater"]
        assert th["primary_purpose_domain"] in {"math", "code"}
        assert th["idle_fractal_entropy_bits"] > 1.5
        assert "sapphire reef fish" in th["surfaced_chimera"]
        assert th["intuition_compelling"] is False
        assert th["intuition_rationale_opaque"] is True
        assert th["distractor_blocked"] is True
        assert th["pre_action_selected"] == "staged_verify"
        assert "rush_deploy" in th["pre_action_vetoed"]
        assert th["external_monologue_leaks"] == 0
        assert "[CANVAS:" in th["canvas_ascii"]

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/theater" in html
        assert "theater-canvas" in html
    finally:
        srv.stop()

    print(
        f"[PASS] Glion v1.4.0 Live /theater & CLI: purpose={th['primary_purpose_domain']} | "
        f"chimera='{th['surfaced_chimera']}' | intuition='{th['aligned_intuition_clue']}' "
        f"(align={th['intuition_alignment_score']:.2f}) | pre_action={th['pre_action_selected']} "
        f"(vetoed={th['pre_action_vetoed']}) | leaks={th['external_monologue_leaks']}"
    )
    print("All Glion v1.4.0 Inner Theater Dashboard & CLI checks passed.")


if __name__ == "__main__":
    main()
