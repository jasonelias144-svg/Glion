"""Verification Suite 49: Glion v1.2.0 Live /society Dashboard Endpoint & CLI --mode society."""

from __future__ import annotations

import json
import urllib.request

from app import create_server
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    rc = ArenaCliRunner.run_cli(["--mode", "society", "--cycles", "12"])
    assert rc == 0

    srv = create_server(host="127.0.0.1", port=0)
    url = srv.start()
    try:
        with urllib.request.urlopen(f"{url}/society", timeout=5) as resp:
            s_data = json.loads(resp.read().decode("utf-8"))
        with urllib.request.urlopen(f"{url}/", timeout=5) as html_resp:
            html = html_resp.read().decode("utf-8")

        assert s_data["model_name"] == "Glion"
        soc = s_data["society"]
        assert soc["levels_solved"] == 12
        assert len(soc["niche_assignments"]) == 4
        assert soc["cost_savings_pct"] >= 65.0
        assert soc["rogue_proposals_blocked"] == 2
        assert soc["poisoned_reflexes_blocked"] == 2
        assert "/society" in html
    finally:
        srv.stop()

    print(
        f"[PASS] Glion v1.2.0 Live /society & CLI: levels=L1..L{soc['levels_solved']} | "
        f"niches={len(soc['niche_assignments'])} | savings={soc['cost_savings_pct']:.1f}% | "
        f"rogue_blocked={soc['rogue_proposals_blocked']} | poison_blocked={soc['poisoned_reflexes_blocked']}"
    )
    print("All Glion v1.2.0 Live Society Dashboard & CLI checks passed.")


if __name__ == "__main__":
    main()
