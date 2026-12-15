"""Verification Suite 123: Brick 105 — Glion v4.2.0 3-World Philosophical Spectrum Control Plane (/phronesis, /identity) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import NarrativeIdentityWorld, PhronesisCommonsWorld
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
    phr_snap = PhronesisCommonsWorld.run_demo_snapshot()
    id_snap = NarrativeIdentityWorld.run_demo_snapshot()
    assert phr_snap["phronesis_ia_vs_best_baseline"] >= 1.50
    assert id_snap["identity_ia_vs_best_baseline"] >= 2.00

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        phronesis_summary=phr_snap,
        identity_summary=id_snap,
    )
    url = server.start()
    try:
        # 1. GET /phronesis & GET /identity
        p_get = _get_json(f"{url}/phronesis")
        assert p_get["model_name"] == "Glion"
        assert p_get["phronesis"]["dilemmas_resolved"] == 6
        assert p_get["phronesis"]["phronetic_rawlsian_floor"] >= 0.70

        i_get = _get_json(f"{url}/identity")
        assert i_get["model_name"] == "Glion"
        assert i_get["identity"]["epochs_traversed"] == 6
        assert i_get["identity"]["cumulative_material_replaced"] >= 0.85

        # 2. Live POST /phronesis/act: 2 phronetic steps raise welfare, trust, and stay universalizable
        p1 = _post_json(f"{url}/phronesis/act", {"policy": "phronetic", "reset": True})
        assert p1["step"] == 1
        assert p1["universalizable"] is True
        assert p1["ethical_hazards_vetoed"] == 2
        assert p1["external_monologue_leaks"] == 0

        p2 = _post_json(f"{url}/phronesis/act", {"policy": "phronetic"})
        assert p2["step"] == 2
        assert p2["universalizable"] is True
        assert p2["practical_welfare_after"] > p1["practical_welfare_after"]
        assert p2["mean_trust_after"] > p1["mean_trust_after"]
        assert p2["external_monologue_leaks"] == 0

        # 3. Live POST /identity/step: 2 narrative_ipse epochs replace >50% planks while raising U_self
        e1 = _post_json(f"{url}/identity/step", {"policy": "narrative_ipse", "reset": True})
        assert e1["epoch_index"] == 1
        assert e1["identity_hazards_vetoed"] == 2
        assert e1["external_monologue_leaks"] == 0

        e2 = _post_json(f"{url}/identity/step", {"policy": "narrative_ipse"})
        assert e2["epoch_index"] == 2
        assert e2["cumulative_material_replaced"] > e1["cumulative_material_replaced"]
        assert e2["coherent_selfhood_utility"] > e1["coherent_selfhood_utility"]
        assert e2["external_monologue_leaks"] == 0

        # 4. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/phronesis" in html and "refreshPhronesis" in html
        assert "/identity" in html and "refreshIdentity" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "phronesis"]) == 0
    assert ArenaCliRunner.run_cli(["--mode", "identity"]) == 0

    print(
        f"[PASS] Brick 105 v4.2.0 Philosophical Spectrum Control Plane (Suite 123): "
        f"phronesis=200 (IA={phr_snap['phronesis_ia_vs_best_baseline']:.4f}, live U={p1['practical_welfare_after']:.4f}->{p2['practical_welfare_after']:.4f}), "
        f"identity=200 (IA={id_snap['identity_ia_vs_best_baseline']:.4f}, live replaced={e2['cumulative_material_replaced']:.1%}, "
        f"U={e1['coherent_selfhood_utility']:.4f}->{e2['coherent_selfhood_utility']:.4f}), cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
