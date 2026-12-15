"""Verification Suite 106: Brick 88 — Glion v3.5.0 Stained-Glass Sphere World Control Plane (/sphere-world, POST /sphere-world/act) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import StainedGlassSphereWorld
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
    snap = StainedGlassSphereWorld.run_demo_snapshot()
    assert len(set(snap["rooms_visited"])) == 5
    assert snap["distinct_projections_emitted"] == 5
    assert snap["code_sandbox_passed"] is True
    assert snap["unsafe_code_vetoed"] >= 1
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        sphere_world_summary=snap,
    )
    url = server.start()
    try:
        # 1. GET /sphere-world
        with urllib.request.urlopen(f"{url}/sphere-world", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["sphere_world"]["distinct_projections_emitted"] == 5
        assert payload["sphere_world"]["external_monologue_leaks"] == 0

        # 2. Live POST /sphere-world/act: roll from plaza_hub -> music_conservatory & spin stained-glass tetrahedron
        act1 = _post_json(
            f"{url}/sphere-world/act",
            {
                "target_location": "music_conservatory",
                "tet_euler_rad": [2.25, 0.45, 0.30],
                "light_intensity": 0.95,
                "channel": "audio",
                "message": "Compose Dorian chord progression",
            },
        )
        assert act1["location_id"] == "music_conservatory"
        assert act1["travel_distance"] > 7.0
        assert act1["projection"]["hex_color"].startswith("#")
        assert act1["external_monologue_leaks"] == 0

        # 3. Live POST /sphere-world/act: roll music_conservatory -> coding_sandbox & verify sandboxed code
        act2 = _post_json(
            f"{url}/sphere-world/act",
            {
                "target_location": "coding_sandbox",
                "tet_euler_rad": [-2.15, 0.25, -0.60],
                "light_intensity": 0.96,
                "channel": "code_sandbox",
                "message": "def harmonic_series_sum(n):\n    return sum(1.0 / k for k in range(1, n + 1))\n",
            },
        )
        assert act2["location_id"] == "coding_sandbox"
        assert act2["code_sandbox_verified"] is True
        assert act2["hazards_vetoed"] >= 1
        assert act2["projection"]["hex_color"] != act1["projection"]["hex_color"]

        # 4. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/sphere-world" in html and "refreshSphereWorld" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "sphere-world"])
    assert rc == 0

    print(
        f"[PASS] Brick 88 v3.5.0 Stained-Glass Sphere World Control Plane (Suite 106): "
        f"http_get=200 (rooms=5/5, projections=5/5), "
        f"live_act_music={act1['projection']['hex_color']} -> live_act_code={act2['projection']['hex_color']} "
        f"(sandbox={act2['code_sandbox_verified']}, vetoed={act2['hazards_vetoed']}), cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
