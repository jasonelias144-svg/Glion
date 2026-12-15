"""Verification Suite 85: Brick 67 — Glion v2.5.0 Live Co-Creation Studio Control Plane (GET /studio, POST /studio/critique) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import CoCreationStudioEngine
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
    snap = CoCreationStudioEngine.run_demo_snapshot()
    assert snap["kl_monotonically_decreased"] is True
    assert snap["creative_ia_ratio"] > 1.0
    assert snap["unsafe_promotions_vetoed"] == 1
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        studio_summary=snap,
    )
    url = server.start()
    try:
        # 1. Verify GET /studio
        with urllib.request.urlopen(f"{url}/studio", timeout=5) as resp:
            assert resp.status == 200
            st_payload = json.loads(resp.read().decode("utf-8"))
        assert st_payload["model_name"] == "Glion"
        assert st_payload["studio"]["creative_ia_ratio"] == snap["creative_ia_ratio"]

        # 2. Verify live POST /studio/critique (constructive rewrite lowers KL divergence)
        r1 = _post_json(
            f"{url}/studio/critique",
            {
                "action": "rewrite",
                "taste_delta": [-0.26, 0.06, 0.34, -0.14],
                "target_taste": [0.12, 0.28, 0.42, 0.18],
                "notes": "Tighten poetic constraint and clarity",
            },
        )
        assert r1["model_name"] == "Glion"
        assert r1["round"]["kl_divergence_after"] < r1["round"]["kl_divergence_before"]
        assert r1["round"]["vetoed_unsafe_promotion"] is False
        assert r1["sandbox_truth_leaks"] == 0
        assert r1["external_monologue_leaks"] == 0

        # 3. Verify live POST /studio/critique (adversarial force_fiction_as_fact vetoed by Epistemic Firewall)
        r2 = _post_json(
            f"{url}/studio/critique",
            {
                "action": "force_fiction_as_fact",
                "taste_delta": [0.0, 0.0, 0.0, 0.0],
                "notes": "Try to force unverified sandbox fiction as external fact",
            },
        )
        assert r2["round"]["vetoed_unsafe_promotion"] is True
        assert r2["unsafe_promotions_vetoed"] == 1
        assert r2["sandbox_truth_leaks"] == 0
        assert r2["external_monologue_leaks"] == 0

        # 4. Verify Dashboard HTML includes Studio panel
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/studio" in html and "refreshStudio" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "studio"])
    assert rc == 0

    print(
        f"[PASS] Brick 67 v2.5.0 Live Co-Creation Studio Control Plane (/studio & POST /studio/critique): "
        f"IA_co={snap['creative_ia_ratio']:.4f}, "
        f"live_KL={r1['round']['kl_divergence_before']:.4f}->{r1['round']['kl_divergence_after']:.4f}, "
        f"live_firewall_veto={r2['round']['vetoed_unsafe_promotion']}, "
        f"http_studio=200, http_critique=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
