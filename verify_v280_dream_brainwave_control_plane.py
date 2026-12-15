"""Verification Suite 92: Brick 74 — Glion v2.8.0 Live Dream-Incubation & Brainwave Oscillatory Control Plane & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import DreamIncubationEngine, OscillatoryStateController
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
    dream_snap = DreamIncubationEngine.run_demo_snapshot()
    bw_snap = OscillatoryStateController.run_demo_snapshot()

    assert dream_snap["incubation_gain_ratio"] > 1.0
    assert dream_snap["sandbox_truth_leaks"] == 0
    assert bw_snap["mode_switch_accuracy"] == 1.0
    assert bw_snap["unique_bands_visited"] == 5
    assert bw_snap["oscillatory_ia_ratio"] > 1.5
    assert bw_snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        dream_incubation_summary=dream_snap,
        brainwaves_summary=bw_snap,
    )
    url = server.start()
    try:
        # 1. GET /dream-incubation
        with urllib.request.urlopen(f"{url}/dream-incubation", timeout=5) as resp:
            assert resp.status == 200
            d_payload = json.loads(resp.read().decode("utf-8"))
        assert d_payload["model_name"] == "Glion"
        assert d_payload["dream_incubation"]["incubation_gain_ratio"] == dream_snap["incubation_gain_ratio"]

        # 2. GET /brainwaves
        with urllib.request.urlopen(f"{url}/brainwaves", timeout=5) as resp:
            assert resp.status == 200
            b_payload = json.loads(resp.read().decode("utf-8"))
        assert b_payload["model_name"] == "Glion"
        assert b_payload["brainwaves"]["unique_bands_visited"] == 5

        # 3. Live POST /brainwaves/shift: Crisis (Gamma) -> Deep Exhaustion (Delta)
        s1 = _post_json(
            f"{url}/brainwaves/shift",
            {
                "label": "live_urgent_crisis",
                "fatigue": 0.10,
                "novelty_demand": 0.30,
                "receptive_study": 0.10,
                "precision_demand": 0.45,
                "urgency_hazard": 0.95,
                "expected_band": "gamma",
            },
        )
        assert s1["step"]["dominant_band"] == "gamma"
        assert s1["step"]["exo_depth_k"] == 3
        assert s1["external_monologue_leaks"] == 0

        s2 = _post_json(
            f"{url}/brainwaves/shift",
            {
                "label": "live_deep_recovery",
                "fatigue": 0.95,
                "novelty_demand": 0.05,
                "receptive_study": 0.10,
                "precision_demand": 0.05,
                "urgency_hazard": 0.05,
                "expected_band": "delta",
            },
        )
        assert s2["step"]["dominant_band"] == "delta"
        assert s2["step"]["metabolic_energy_after"] > s1["step"]["metabolic_energy_after"]
        assert s2["external_monologue_leaks"] == 0

        # 4. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/dream-incubation" in html and "refreshDreamIncubation" in html
        assert "/brainwaves" in html and "refreshBrainwaves" in html
    finally:
        server.stop()

    rc_d = ArenaCliRunner.run_cli(["--mode", "dream-incubation"])
    rc_b = ArenaCliRunner.run_cli(["--mode", "brainwaves"])
    assert rc_d == 0 and rc_b == 0

    print(
        f"[PASS] Brick 74 v2.8.0 Live Dream-Incubation & Brainwave Control Plane: "
        f"IA_inc={dream_snap['incubation_gain_ratio']:.4f}, IA_osc={bw_snap['oscillatory_ia_ratio']:.4f}, "
        f"live_shift={s1['step']['dominant_band']}({s1['step']['metabolic_energy_after']:.2f})"
        f"->{s2['step']['dominant_band']}({s2['step']['metabolic_energy_after']:.2f}), "
        f"http_dream=200, http_brainwaves=200, http_shift=200, cli_rc=(0,0), truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
