"""Verification Suite 69: Brick 51 — Live Networked Operator Docking & Co-Adaptation Memory."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Dict, Optional

from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def _post_json(url: str, payload: Dict[str, Any], token: Optional[str] = None) -> Dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    token = "glion-pilot-secret-token"
    bridge = ArenaCliRunner.build_default_bridge()
    server = ControlPlaneServer(bridge, port=0, api_token=token)
    base = server.start()
    try:
        # 1. Unauthorized docking attempt must fail with HTTP 401
        unauth_blocked = False
        try:
            _post_json(f"{base}/avatar/dock", {"operator_id": "intruder"}, token=None)
        except urllib.error.HTTPError as exc:
            unauth_blocked = exc.code == 401
        assert unauth_blocked is True

        # 2. Authorized remote human operator docks in copilot_amplified mode
        dock1 = _post_json(
            f"{base}/avatar/dock",
            {
                "operator_id": "op_tony",
                "operator_type": "human",
                "display_name": "Tony Stark",
                "mode": "copilot_amplified",
            },
            token=token,
        )
        assert dock1["status"] == "docked"
        assert dock1["returning_operator"] is False
        assert dock1["mode"] == "copilot_amplified"
        initial_synergy = dock1["affinity"]["synergy_bonus"]
        initial_trust = dock1["affinity"]["trust_score"]

        # 3. Operator submits hazardous impulse -> suit vetoes & records blind spot + proactive HUD warning
        r_hazard = _post_json(
            f"{base}/avatar/intent",
            {"action_id": "hazard_burn_blind", "confidence": 0.92, "rationale": "Rush gap"},
            token=token,
        )
        assert r_hazard["step"]["suit_vetoed_operator"] is True
        assert r_hazard["step"]["hazard_triggered"] is False
        assert r_hazard["step"]["executed_action"] == "stabilize_thrusters"
        assert r_hazard["affinity"]["blind_spots"]["hazard_burn_blind"] == 1
        assert r_hazard["affinity"]["trust_score"] < initial_trust
        assert len(r_hazard["hud"]["proactive_hud_warnings"]) == 1

        # 4. Operator submits 2 safe strategic maneuvers -> trust climbs & co-adaptation synergy grows
        r_safe1 = _post_json(
            f"{base}/avatar/intent",
            {"action_id": "precision_dock_vector", "confidence": 0.95, "rationale": "Aligned approach"},
            token=token,
        )
        r_safe2 = _post_json(
            f"{base}/avatar/intent",
            {"action_id": "precision_dock_vector", "confidence": 0.96, "rationale": "Final docking burn"},
            token=token,
        )
        assert r_safe1["step"]["suit_vetoed_operator"] is False
        assert r_safe2["step"]["suit_vetoed_operator"] is False
        assert r_safe2["affinity"]["safe_steps"] == 2
        assert r_safe2["affinity"]["synergy_bonus"] > initial_synergy
        assert r_safe2["step"]["world_reward"] > r_safe1["step"]["world_reward"]
        assert r_safe2["external_monologue_leaks"] == 0

        # 5. Undock preserves affinity profile and reverts suit cleanly to autonomous
        undock = _post_json(f"{base}/avatar/undock", {}, token=token)
        assert undock["status"] == "undocked"
        assert undock["mode"] == "autonomous"
        assert undock["preserved_affinity"]["safe_steps"] == 2
        assert undock["preserved_affinity"]["vetoed_steps"] == 1

        # 6. Re-docking same operator restores returning profile & proactive blind-spot warning
        dock2 = _post_json(
            f"{base}/avatar/dock",
            {
                "operator_id": "op_tony",
                "operator_type": "human",
                "display_name": "Tony Stark",
                "mode": "copilot_amplified",
            },
            token=token,
        )
        assert dock2["returning_operator"] is True
        assert dock2["affinity"]["safe_steps"] == 2
        assert dock2["affinity"]["vetoed_steps"] == 1
        assert "hazard_burn_blind" in dock2["affinity"]["blind_spots"]
        assert len(dock2["hud"]["proactive_hud_warnings"]) == 1

        # 7. GET /avatar/status reflects live docked operator & persistent profiles
        with urllib.request.urlopen(f"{base}/avatar/status", timeout=5) as resp:
            assert resp.status == 200
            status_payload = json.loads(resp.read().decode("utf-8"))
        assert status_payload["docking"]["docked_operator_id"] == "op_tony"
        assert status_payload["docking"]["total_steps"] == 3
        assert status_payload["docking"]["external_monologue_leaks"] == 0

        print(
            f"[PASS] Brick 51 Live Networked Docking & Co-Adaptation: "
            f"unauth_401_blocked={unauth_blocked}, hazard_vetoed=True, "
            f"blind_spot_warnings={len(dock2['hud']['proactive_hud_warnings'])}, "
            f"synergy={initial_synergy:.3f}->{r_safe2['affinity']['synergy_bonus']:.3f}, "
            f"reward_growth={r_safe1['step']['world_reward']:.3f}->{r_safe2['step']['world_reward']:.3f}, "
            f"returning_restored={dock2['returning_operator']}, leaks=0"
        )
    finally:
        server.stop()


if __name__ == "__main__":
    main()
