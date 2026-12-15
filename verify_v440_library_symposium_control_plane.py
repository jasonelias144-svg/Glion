"""Verification Suite 128: Brick 110 — Glion v4.4.0 Knowledge Library & Multi-Glion Symposium Control Plane & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import KnowledgeTaxonomyLibrary, PhilosophicalSymposiumWorld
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
    with urllib.request.urlopen(req, timeout=15) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    lib_snap = KnowledgeTaxonomyLibrary.run_demo_snapshot()
    symp_snap = PhilosophicalSymposiumWorld.run_demo_snapshot()
    assert lib_snap["library_navigation_ia_ratio"] >= 2.20
    assert symp_snap["symposium_ia_vs_best_baseline"] >= 2.20

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        library_summary=lib_snap,
        symposium_summary=symp_snap,
    )
    url = server.start()
    try:
        # 1. GET /library & GET /symposium
        l_get = _get_json(f"{url}/library")
        assert l_get["model_name"] == "Glion"
        assert l_get["library"]["total_taxonomy_nodes"] == 25
        assert l_get["library"]["sqlite_persistence_reopen_verified"] is True

        s_get = _get_json(f"{url}/symposium")
        assert s_get["model_name"] == "Glion"
        assert s_get["symposium"]["participant_count"] == 4
        assert s_get["symposium"]["library_citations_verified"] == 6

        # 2. Live POST /library/zoom: 1-level zoom into 'philosophy' + guided branch zoom to 'bach_counterpoint'
        z1 = _post_json(f"{url}/library/zoom", {"node_id": "philosophy"})
        assert z1["model_name"] == "Glion"
        assert z1["node_id"] == "philosophy"
        child_ids = {c["node_id"] for c in z1["children"]}
        assert "metaphysics_ontology" in child_ids and "practical_ethics" in child_ids

        z2 = _post_json(
            f"{url}/library/zoom",
            {
                "query_tags": ["arts", "music", "counterpoint", "bach", "harmony"],
                "target_node_id": "bach_counterpoint",
            },
        )
        assert z2["navigation"]["reached_target"] is True
        assert z2["navigation"]["retrieval_speedup"] >= 2.0
        assert z2["navigation"]["engrams_recalled"] >= 1

        # 3. Live POST /symposium/run
        s_live = _post_json(f"{url}/symposium/run", {"session_id": "live_v44_symposium"})
        assert s_live["symposium"]["session_id"] == "live_v44_symposium"
        assert s_live["symposium"]["library_citations_verified"] == 6
        assert s_live["symposium"]["external_monologue_leaks"] == 0

        # 4. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/library" in html and "refreshLibrary" in html
        assert "/symposium" in html and "refreshSymposium" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "library"]) == 0
    assert ArenaCliRunner.run_cli(["--mode", "symposium"]) == 0

    print(
        f"[PASS] Brick 110 v4.4.0 Library & Symposium Control Plane (Suite 128): "
        f"library=200 (IA_lib={lib_snap['library_navigation_ia_ratio']:.4f}, zoom_speedup={z2['navigation']['retrieval_speedup']:.2f}x), "
        f"symposium=200 (IA_symp={symp_snap['symposium_ia_vs_best_baseline']:.4f}, cites=6/6), cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
