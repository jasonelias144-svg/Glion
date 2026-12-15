"""Verification Suite 68: Brick 49 — Multi-Avatar Shared World, Live Docking Bay (/avatar), & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import SharedWorldArena
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    # 1. Verify SharedWorldArena multi-avatar demo snapshot (3 suits, 3 modes, hot-swap, Team IA > 1.0)
    snap = SharedWorldArena.run_demo_snapshot()
    assert snap["world_id"] == "orbital_docking_bay"
    assert snap["suit_count"] == 3
    assert snap["total_ticks"] == 3
    assert set(snap["modes_observed"]) == {"autonomous", "copilot_amplified", "avatar_direct"}
    assert snap["operator_hazards_vetoed"] == 1
    assert snap["hotswaps_executed"] == 1
    assert snap["synergy_bonuses_earned"] >= 2
    assert snap["team_amplified"] is True
    assert snap["team_ia_ratio"] > 1.0
    assert snap["external_monologue_leaks"] == 0

    # Confirm mid-mission hot-swap moved human operator from suit_alpha -> suit_gamma on Tick 3
    t2_slots = {s["suit_id"]: s for s in snap["tick_rows"][1]["slots"]}
    t3_slots = {s["suit_id"]: s for s in snap["tick_rows"][2]["slots"]}
    assert t2_slots["suit_alpha"]["mode"] == "copilot_amplified"
    assert t2_slots["suit_gamma"]["mode"] == "autonomous"
    assert t3_slots["suit_alpha"]["mode"] == "autonomous"
    assert t3_slots["suit_gamma"]["mode"] == "copilot_amplified"
    assert t3_slots["suit_gamma"]["operator_id"] == "op_human_lead"

    # 2. Verify live ControlPlaneServer GET /avatar & dashboard HTML integration
    bridge = ArenaCliRunner.build_default_bridge()
    server = ControlPlaneServer(bridge, port=0, avatar_summary=snap)
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/avatar", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["avatar"]["team_ia_ratio"] == snap["team_ia_ratio"]
        assert payload["avatar"]["hotswaps_executed"] == 1

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/avatar" in html and "refreshAvatar" in html
    finally:
        server.stop()

    # 3. Verify CLI --mode model-avatar
    rc = ArenaCliRunner.run_cli(["--mode", "model-avatar"])
    assert rc == 0

    print(
        f"[PASS] Brick 49 Shared World & Live Docking Bay (/avatar): "
        f"suits={snap['suit_count']}, ticks={snap['total_ticks']}, modes=3/3, "
        f"vetoed={snap['operator_hazards_vetoed']}, hotswaps={snap['hotswaps_executed']}, "
        f"synergies={snap['synergy_bonuses_earned']}, "
        f"team_IA={snap['team_ia_ratio']:.4f} (reward={snap['total_team_reward']:.2f}), "
        f"http_avatar=200, cli_rc={rc}, leaks={snap['external_monologue_leaks']}"
    )


if __name__ == "__main__":
    main()
