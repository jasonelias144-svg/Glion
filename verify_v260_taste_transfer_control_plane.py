"""Verification Suite 87: Brick 69 — Glion v2.6.0 Live Two-Studio HTTP Signed Taste Passport Handoff & CLI."""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from model_avatar import TastePassportTransferEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def _post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    snap = TastePassportTransferEngine.run_demo_snapshot()
    assert snap["same_domain_exact_restore"] is True
    assert snap["tampered_weights_blocked"] is True
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    secret = "glion_v260_two_studio_handoff_secret"
    server_a = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        signing_secret=secret,
        taste_transfer_summary=snap,
    )
    server_b = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        signing_secret=secret,
        taste_transfer_summary=snap,
    )
    url_a = server_a.start()
    url_b = server_b.start()
    try:
        # 1. GET /taste-transfer on Studio A
        with urllib.request.urlopen(f"{url_a}/taste-transfer", timeout=5) as resp:
            assert resp.status == 200
            tt_payload = json.loads(resp.read().decode("utf-8"))
        assert tt_payload["model_name"] == "Glion"
        assert tt_payload["taste_transfer"]["mean_kl_reduction_pct"] == snap["mean_kl_reduction_pct"]

        # 2. Calibrate taste + trigger 1 firewall veto on Studio A (poetry_studio)
        _post_json(
            f"{url_a}/studio/critique",
            {"action": "rewrite", "taste_delta": [-0.30, 0.10, 0.35, -0.15]},
        )
        _post_json(
            f"{url_a}/studio/critique",
            {"action": "force_fiction_as_fact", "taste_delta": [0.0, 0.0, 0.0, 0.0]},
        )

        # 3. Export HMAC-SHA256 Signed Taste Passport from Studio A
        exp = _post_json(
            f"{url_a}/studio/passport/export",
            {"creator_id": "creator_alpha", "source_domain": "poetry_studio"},
        )
        passport = exp["passport"]
        assert passport["payload"]["unsafe_promotions_vetoed"] == 1

        # 4. Attempt tampered import on Studio B -> must return HTTP 400
        tampered = json.loads(json.dumps(passport))
        tampered["payload"]["unsafe_promotions_vetoed"] = 0
        tamper_400 = False
        try:
            _post_json(
                f"{url_b}/studio/passport/import",
                {"passport": tampered, "target_domain": "music_counterpoint_studio"},
            )
        except urllib.error.HTTPError as err:
            tamper_400 = err.code == 400
        assert tamper_400 is True

        # 5. Import valid signed passport on Studio B (music_counterpoint_studio) -> HTTP 200
        imp = _post_json(
            f"{url_b}/studio/passport/import",
            {"passport": passport, "target_domain": "music_counterpoint_studio", "transfer_alpha": 0.78},
        )
        assert imp["model_name"] == "Glion"
        assert imp["target_domain"] == "music_counterpoint_studio"
        assert imp["preserved_vetoes"] == 1
        assert len(imp["imported_weights"]) == 4

        # 6. Dashboard HTML check
        with urllib.request.urlopen(f"{url_a}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/taste-transfer" in html and "refreshTasteTransfer" in html
    finally:
        server_a.stop()
        server_b.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "taste-transfer"])
    assert rc == 0

    print(
        f"[PASS] Brick 69 v2.6.0 Two-Studio HTTP Signed Taste Passport Handoff: "
        f"tamper_400={tamper_400}, studio_b_vetoes={imp['preserved_vetoes']}, "
        f"studio_b_weights={imp['imported_weights']}, "
        f"http_taste_transfer=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
