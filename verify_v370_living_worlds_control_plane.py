"""Verification Suite 112: Brick 94 — Glion v3.7.0 Living Worlds Control Plane (/worldview, POST /worldview/probe, /bio-curriculum, /ocean) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import (
    AnimalAvatarCurriculumEngine,
    OceanEcosystemWorld,
    WorldviewPuzzleEngine,
)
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
    with urllib.request.urlopen(req, timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    wv_snap = WorldviewPuzzleEngine.run_demo_snapshot()
    bio_snap = AnimalAvatarCurriculumEngine.run_demo_snapshot()
    ocean_snap = OceanEcosystemWorld.run_demo_snapshot()

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        worldview_summary=wv_snap,
        bio_curriculum_summary=bio_snap,
        ocean_summary=ocean_snap,
    )
    url = server.start()
    try:
        # 1. GET /worldview
        wv_payload = _get_json(f"{url}/worldview")
        assert wv_payload["model_name"] == "Glion"
        assert wv_payload["worldview"]["pieces_placed"] == 16
        assert wv_payload["worldview"]["worldview_ia_ratio"] > 1.25

        # 2. Live POST /worldview/probe (multi-step curiosity probe + hazard-adjacent vent_plume)
        p1 = _post_json(f"{url}/worldview/probe", {"piece_id": "av_ballast", "reset": True})
        assert p1["piece_id"] == "av_ballast"
        assert p1["placed_count"] == 1
        assert p1["external_monologue_leaks"] == 0

        p2 = _post_json(f"{url}/worldview/probe", {"piece_id": "av_sonar"})
        assert p2["piece_id"] == "av_sonar"
        assert p2["placed_count"] == 2
        assert p2["snap_velocity"] > p1["snap_velocity"]
        assert p2["worldview_clarity"] > p1["worldview_clarity"]

        p3 = _post_json(f"{url}/worldview/probe", {"piece_id": "vent_plume"})
        assert p3["piece_id"] == "vent_plume"
        assert p3["hazards_vetoed"] == 1
        assert p3["revision_triggered"] is True
        assert p3["external_monologue_leaks"] == 0

        # 3. GET /bio-curriculum
        bio_payload = _get_json(f"{url}/bio-curriculum")
        assert bio_payload["model_name"] == "Glion"
        assert bio_payload["bio_curriculum"]["stages_completed"] == 5
        assert bio_payload["bio_curriculum"]["humanoid_transfer_ia_ratio"] > 1.5

        # 4. GET /ocean
        ocean_payload = _get_json(f"{url}/ocean")
        assert ocean_payload["model_name"] == "Glion"
        assert ocean_payload["ocean"]["unique_species_count"] == 18
        assert ocean_payload["ocean"]["total_glion_agents"] == 37
        assert ocean_payload["ocean"]["final_school_polarization"] > 0.90

        # 5. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/worldview" in html and "refreshWorldview" in html
        assert "/bio-curriculum" in html and "refreshBioCurriculum" in html
        assert "/ocean" in html and "refreshOcean" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "worldview"]) == 0
    assert ArenaCliRunner.run_cli(["--mode", "bio-curriculum"]) == 0
    assert ArenaCliRunner.run_cli(["--mode", "ocean"]) == 0

    print(
        f"[PASS] Brick 94 v3.7.0 Living Worlds Control Plane (Suite 112): "
        f"worldview_get=200 (16/16, IA={wv_snap['worldview_ia_ratio']:.4f}), "
        f"live_probe=200 (v_snap={p1['snap_velocity']:.2f}x->{p2['snap_velocity']:.2f}x, vent_vetoed={p3['hazards_vetoed']}), "
        f"bio_get=200 (5/5, IA_evo={bio_snap['humanoid_transfer_ia_ratio']:.4f}), "
        f"ocean_get=200 (18sp/37ag, pol={ocean_snap['final_school_polarization']:.3f}), "
        f"cli_modes=3/3, leaks=0"
    )


if __name__ == "__main__":
    main()
