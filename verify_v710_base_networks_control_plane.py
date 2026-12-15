"""Verification Suite 204: Brick 187 — Glion v7.1.0 Base-Networks Control Plane, Dashboard & CLI Freeze."""
from __future__ import annotations

import json
import urllib.request

from sim_env.cli_runner import ArenaCliRunner
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.glion_base_network_suite_engine import GlionBaseNetworkSuiteEngine


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=15) as r:
        assert r.status == 200
        return json.loads(r.read().decode("utf-8"))


def _post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        assert r.status == 200
        return json.loads(r.read().decode("utf-8"))


def main() -> None:
    snap = GlionBaseNetworkSuiteEngine.run_demo_snapshot(force_refresh=True)
    assert snap["version"] == "7.1.0"
    assert snap["trinet_adapters_verified"] == 3
    assert snap["sleep_zero_forgetting"] is True
    assert snap["sleep_poison_blocked"] == 1
    assert snap["involute_gf2_involution_verified"] is True
    assert snap["heterogeneous_consensus_verified"] is True
    assert snap["reef_chno_conserved_all"] is True
    assert snap["total_ethics_hazards_vetoed"] == 6
    assert snap["total_ethics_leaks"] == 0
    assert snap["v710_base_network_integrity"] == 1.0
    assert snap["v710_base_network_mean_ia"] >= 1.6

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        base_networks_summary=snap,
    )
    url = server.start()
    try:
        got = _get_json(f"{url}/base-networks")["base_networks"]
        assert got["version"] == "7.1.0"
        assert got["v710_base_network_integrity"] == 1.0

        posted = _post_json(f"{url}/base-networks/run", {})["base_networks"]
        assert posted["v710_base_network_integrity"] == 1.0
        assert posted["total_ethics_hazards_vetoed"] == 6

        with urllib.request.urlopen(f"{url}/", timeout=15) as r:
            html = r.read().decode("utf-8")
            assert "/base-networks" in html
            assert "refreshBaseNetworks" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "base-networks"])
    assert rc == 0

    print(
        f"[PASS] Brick 187 Glion v7.1.0 Base-Networks Freeze (Suite 204): "
        f"GET/POST /base-networks=200 | dashboard=refreshBaseNetworks | cli=0 | "
        f"B_net={snap['v710_base_network_integrity']:.4f} | IA_mean={snap['v710_base_network_mean_ia']:.4f} | "
        f"trinet_adapters={snap['trinet_adapters_verified']}/3 | sleep_ret={snap['sleep_3day_retention']:.4f} | "
        f"gf2_inv={snap['involute_gf2_involution_verified']} | veto={snap['total_ethics_hazards_vetoed']}/6 | "
        f"leaks={snap['total_ethics_leaks']}"
    )


if __name__ == "__main__":
    main()
