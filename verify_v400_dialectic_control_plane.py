"""Verification Suite 118: Brick 100 — Glion v4.0.0 Dialectical Philosophy Control Plane (/dialectic, POST /dialectic/step) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import DialecticalPhilosophyEngine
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
    snap = DialecticalPhilosophyEngine.run_demo_snapshot()
    assert snap["turns_executed"] == 6
    assert snap["dialectical_ia_vs_best_baseline"] > 1.45

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        dialectic_summary=snap,
    )
    url = server.start()
    try:
        # 1. GET /dialectic
        payload = _get_json(f"{url}/dialectic")
        assert payload["model_name"] == "Glion"
        assert payload["dialectic"]["turns_executed"] == 6
        assert payload["dialectic"]["new_directions_opened"] == 3

        # 2. Live POST /dialectic/step: Partner seed expansion -> Self-Adversarial outside contraction
        s1 = _post_json(
            f"{url}/dialectic/step",
            {
                "mode": "philosophical_partner",
                "thesis": "True understanding requires holding a worldview while questioning it from outside.",
                "focus_point": "Single seed: questioning from outside opens inside-outside detachment",
                "seed_fertility": 0.92,
                "reset": True,
            },
        )
        assert s1["turn_index"] == 1
        assert s1["mode"] == "philosophical_partner"
        assert s1["novelty"] > 0.50
        assert s1["external_monologue_leaks"] == 0

        s2 = _post_json(
            f"{url}/dialectic/step",
            {
                "mode": "self_adversarial",
                "focus_point": "Outside critic: test whether detachment weakens commitment or clarifies it",
            },
        )
        assert s2["turn_index"] == 2
        assert s2["mode"] == "self_adversarial"
        assert s2["overreach"] < s1["overreach"]
        assert s2["grounding"] > s1["grounding"]
        assert s2["utility"] > s1["utility"]
        assert s2["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/dialectic" in html and "refreshDialectic" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "dialectic"]) == 0

    print(
        f"[PASS] Brick 100 v4.0.0 Dialectical Philosophy Control Plane (Suite 118): "
        f"get=200 (IA_dial={snap['dialectical_ia_vs_best_baseline']:.4f}), "
        f"live_step=200 (partner->self_adv: overreach={s1['overreach']:.3f}->{s2['overreach']:.3f}, "
        f"U={s1['utility']:.4f}->{s2['utility']:.4f}), cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
