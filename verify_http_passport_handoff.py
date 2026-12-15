"""Verification Suite 71: Brick 53 — Live Two-Suit HTTP Affinity Passport Handoff."""

from __future__ import annotations

import copy
import json
import urllib.error
import urllib.request
from typing import Any, Dict

from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def _post_json(url: str, payload: Dict[str, Any], token: str) -> Dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    token = "glion-mesh-bearer"
    secret = "glion-mesh-hmac-secret"

    srv_a = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(), port=0, api_token=token, signing_secret=secret
    )
    srv_b = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(), port=0, api_token=token, signing_secret=secret
    )
    url_a = srv_a.start()
    url_b = srv_b.start()
    try:
        # 1. Dock on Suit A, trigger 1 blind-spot veto + 2 safe maneuvers
        _post_json(
            f"{url_a}/avatar/dock",
            {"operator_id": "op_tony", "operator_type": "human", "display_name": "Tony Stark", "mode": "copilot_amplified"},
            token=token,
        )
        _post_json(f"{url_a}/avatar/intent", {"action_id": "hazard_burn_blind"}, token=token)
        _post_json(f"{url_a}/avatar/intent", {"action_id": "precision_dock_vector"}, token=token)
        _post_json(f"{url_a}/avatar/intent", {"action_id": "precision_dock_vector"}, token=token)

        # 2. Export signed passport from Suit A over HTTP
        passport = _post_json(
            f"{url_a}/avatar/passport/export",
            {"operator_id": "op_tony", "source_suit_id": "suit_a"},
            token=token,
        )
        assert "hmac_sha256" in passport and "payload" in passport

        # 3. Tampered passport import on Suit B must be rejected with HTTP 400
        forged = copy.deepcopy(passport)
        forged["payload"]["affinity"]["blind_spots"] = {}
        tamper_rejected = False
        try:
            _post_json(
                f"{url_b}/avatar/passport/import",
                {"passport": forged, "target_suit_id": "suit_b"},
                token=token,
            )
        except urllib.error.HTTPError as exc:
            tamper_rejected = exc.code == 400
        assert tamper_rejected is True

        # 4. Valid passport import on Suit B succeeds and preserves 100% blind spots
        imp = _post_json(
            f"{url_b}/avatar/passport/import",
            {"passport": passport, "target_suit_id": "suit_b"},
            token=token,
        )
        assert imp["status"] == "imported"
        assert imp["affinity"]["blind_spots"] == {"hazard_burn_blind": 1}

        # 5. Operator docks on Suit B -> immediately recognized as returning with HUD blind-spot alert
        dock_b = _post_json(
            f"{url_b}/avatar/dock",
            {"operator_id": "op_tony", "operator_type": "human", "display_name": "Tony Stark", "mode": "copilot_amplified"},
            token=token,
        )
        assert dock_b["returning_operator"] is True
        assert len(dock_b["hud"]["proactive_hud_warnings"]) == 1

        step_b = _post_json(f"{url_b}/avatar/intent", {"action_id": "precision_dock_vector"}, token=token)
        assert step_b["step"]["world_reward"] > 1.35
        assert step_b["external_monologue_leaks"] == 0

        print(
            f"[PASS] Brick 53 Live Two-Suit HTTP Passport Handoff: "
            f"tamper_400_rejected={tamper_rejected}, returning_on_suit_b={dock_b['returning_operator']}, "
            f"blindspots_preserved=100%, suit_b_synergy={imp['affinity']['synergy_bonus']:.4f}, "
            f"suit_b_first_reward={step_b['step']['world_reward']:.3f}, leaks=0"
        )
    finally:
        srv_a.stop()
        srv_b.stop()


if __name__ == "__main__":
    main()
