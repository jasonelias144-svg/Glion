"""Verification Suite 116: Brick 98 — Glion v3.9.0 Spiral Perspective Control Plane (/perspective, POST /perspective/interpret) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import SpiralPerspectiveEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def _post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    snap = SpiralPerspectiveEngine.run_demo_snapshot()
    assert snap["pass3_mean_f1"] == 1.0
    assert snap["spiral_ia_ratio"] > 2.0
    assert snap["false_pattern_apophenia_count"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        perspective_summary=snap,
    )
    url = server.start()
    try:
        # 1. GET /perspective
        payload = _get_json(f"{url}/perspective")
        assert payload["model_name"] == "Glion"
        assert payload["perspective"]["spiral_passes"] == 3
        assert payload["perspective"]["pass3_mean_f1"] == 1.0

        # 2. Live POST /perspective/interpret: compare Sketch (3 pieces) vs Unified (16 pieces) on same immutable data
        early = _post_json(
            f"{url}/perspective/interpret",
            {"artifact_id": "obs_04_monolith_hum", "placed_pieces_count": 3},
        )
        mature = _post_json(
            f"{url}/perspective/interpret",
            {"artifact_id": "obs_04_monolith_hum", "placed_pieces_count": 16},
        )
        assert early["raw_sha256"] == mature["raw_sha256"]
        assert mature["revision"]["fidelity_f1"] > early["revision"]["fidelity_f1"]
        assert mature["revision"]["fidelity_f1"] == 1.0
        assert len(mature["revision"]["recognized_patterns"]) == 5
        assert mature["external_monologue_leaks"] == 0

        # 3. Pure-noise control at full 16-piece worldview still has 0 false positives
        noise = _post_json(
            f"{url}/perspective/interpret",
            {"artifact_id": "obs_06_noise_control", "placed_pieces_count": 16},
        )
        assert noise["revision"]["false_positives"] == 0
        assert len(noise["revision"]["recognized_patterns"]) == 0

        # 4. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/perspective" in html and "refreshPerspective" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "perspective"]) == 0

    print(
        f"[PASS] Brick 98 v3.9.0 Spiral Perspective Control Plane (Suite 116): "
        f"get=200 (IA_spiral={snap['spiral_ia_ratio']:.4f}), "
        f"live_interpret=200 (F1={early['revision']['fidelity_f1']:.3f}->{mature['revision']['fidelity_f1']:.3f}, "
        f"noise_fp=0, sha256_match=True), cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
