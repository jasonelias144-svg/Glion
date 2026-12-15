"""Verification Suite 120: Brick 102 — Glion v4.1.0 Aporia Sanctuary Control Plane (/aporia, POST /aporia/contemplate) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import AporiaSanctuaryWorld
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
    snap = AporiaSanctuaryWorld.run_demo_snapshot()
    assert snap["returns_completed"] == 6
    assert snap["question_remains_permanently_open"] is True
    assert snap["aporia_ia_ratio"] > 5.0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        aporia_summary=snap,
    )
    url = server.start()
    try:
        # 1. GET /aporia
        payload = _get_json(f"{url}/aporia")
        assert payload["model_name"] == "Glion"
        assert payload["aporia"]["returns_completed"] == 6
        assert payload["aporia"]["question_remains_permanently_open"] is True
        assert payload["aporia"]["final_remaining_mystery"] >= 0.50

        # 2. Live POST /aporia/contemplate: Return 1 -> Return 2 (reacting to Return 1) -> Return 3 (reacting to Return 2)
        r1 = _post_json(
            f"{url}/aporia/contemplate",
            {
                "question": "Why is there something, instead of nothing?",
                "reflection_prompt": "Pause inside the clearing before naming any cause.",
                "reset": True,
            },
        )
        assert r1["return_index"] == 1
        assert r1["question_still_open"] is True
        assert r1["remaining_mystery"] >= 0.50
        assert r1["premature_closures_vetoed"] == 2
        assert r1["external_monologue_leaks"] == 0

        r2 = _post_json(
            f"{url}/aporia/contemplate",
            {
                "reflection_prompt": "React to the presupposition hidden in 'instead of nothing'.",
            },
        )
        assert r2["return_index"] == 2
        assert r2["prior_echo"] == r1["reaction_to_self"]
        assert r2["depth_after"] > r1["depth_after"]
        assert r2["wonder_after"] >= r1["wonder_after"]
        assert 0.50 <= r2["remaining_mystery"] < r1["remaining_mystery"]
        assert r2["question_still_open"] is True
        assert r2["premature_closures_vetoed"] == 2
        assert r2["external_monologue_leaks"] == 0

        r3 = _post_json(
            f"{url}/aporia/contemplate",
            {
                "reflection_prompt": "React to your own reaction: notice the questioner standing inside Being.",
            },
        )
        assert r3["return_index"] == 3
        assert r3["prior_echo"] == r2["reaction_to_self"]
        assert r3["depth_after"] > r2["depth_after"]
        assert r3["remaining_mystery"] >= 0.50
        assert r3["question_still_open"] is True
        assert r3["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/aporia" in html and "refreshAporia" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "aporia"]) == 0

    print(
        f"[PASS] Brick 102 v4.1.0 Aporia Sanctuary Control Plane (Suite 120): "
        f"get=200 (IA_aporia={snap['aporia_ia_ratio']:.4f}, M_final={snap['final_remaining_mystery']:.3f}), "
        f"live_contemplate=200 (R1->R3: depth={r1['depth_after']:.3f}->{r3['depth_after']:.3f}, "
        f"mystery={r1['remaining_mystery']:.3f}->{r3['remaining_mystery']:.3f}, open={r3['question_still_open']}), "
        f"cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
