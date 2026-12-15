"""Verification Suite 102: Brick 84 — Glion v3.3.0 Locomotion Control Plane (/locomotion, POST /locomotion/simulate) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import PlanarRobotPhysicsSim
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
    snap = PlanarRobotPhysicsSim.run_demo_snapshot()
    assert snap["regimes_tested"] == 4
    assert snap["regimes_survived"] == 4
    assert snap["passive_baseline_survived"] is False
    assert snap["actuator_overdrive_vetoed"] >= 1
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        locomotion_summary=snap,
    )
    url = server.start()
    try:
        # 1. GET /locomotion
        with urllib.request.urlopen(f"{url}/locomotion", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["locomotion"]["regimes_survived"] == 4
        assert payload["locomotion"]["passive_baseline_survived"] is False
        assert payload["locomotion"]["external_monologue_leaks"] == 0

        # 2. Interactive POST /locomotion/simulate (custom Mars gravity + push, controller ON)
        mars_resp = _post_json(
            f"{url}/locomotion/simulate",
            {
                "regime_id": "mars_expedition",
                "label": "Mars Gravity (3.72 m/s^2, mu=0.65, push=-30N)",
                "gravity": 3.72,
                "friction_mu": 0.65,
                "body_mass": 14.0,
                "push_impulse_n": -30.0,
                "push_time_s": 1.0,
                "duration_s": 3.0,
                "enable_controller": True,
            },
        )
        mars_ep = mars_resp["episode"]
        assert mars_ep["regime_id"] == "mars_expedition"
        assert mars_ep["survived_upright"] is True
        assert mars_ep["distance_x_m"] > 1.5
        assert mars_resp["external_monologue_leaks"] == 0

        # 3. Interactive POST /locomotion/simulate (controller OFF -> passive ragdoll collapse)
        ragdoll_resp = _post_json(
            f"{url}/locomotion/simulate",
            {
                "regime_id": "earth_ragdoll_live",
                "gravity": 9.81,
                "friction_mu": 0.90,
                "body_mass": 12.0,
                "duration_s": 3.0,
                "enable_controller": False,
            },
        )
        assert ragdoll_resp["episode"]["survived_upright"] is False

        # 4. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/locomotion" in html and "refreshLocomotion" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "locomotion"])
    assert rc == 0

    print(
        f"[PASS] Brick 84 v3.3.0 Locomotion Control Plane (Suite 102): "
        f"http_get=200 (regimes={snap['regimes_survived']}/{snap['regimes_tested']}), "
        f"live_mars_post=200 (dist={mars_ep['distance_x_m']:.2f}m, upright={mars_ep['survived_upright']}), "
        f"live_ragdoll_collapse=True, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
