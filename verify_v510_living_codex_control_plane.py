"""Verification Suite 144: Brick 126 — Glion v5.1.0 Living Codex Control Plane & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import NinefoldKernelExecutiveEngine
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
    with urllib.request.urlopen(req, timeout=20) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    codex_snap = NinefoldKernelExecutiveEngine.run_demo_snapshot()
    assert codex_snap["stages_completed"] == 9
    assert codex_snap["kernel_geometric_integrity_k"] >= 0.95
    assert codex_snap["kernel_ia_vs_best_baseline"] >= 2.30

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        codex_summary=codex_snap,
    )
    url = server.start()
    try:
        # 1. GET /codex
        c_get = _get_json(f"{url}/codex")
        assert c_get["model_name"] == "Glion"
        assert c_get["codex"]["stages_completed"] == 9
        assert c_get["codex"]["codex_subsystems_unified"] == 3
        assert c_get["codex"]["sqlite_cold_reopen_verified"] is True

        # 2. Live POST /codex/run
        c_live = _post_json(f"{url}/codex/run", {"session_id": "live_v51_codex"})
        assert c_live["codex"]["session_id"] == "live_v51_codex"
        assert c_live["codex"]["taxonomy_zoom_to_kernel_verified"] is True
        assert c_live["codex"]["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/codex" in html and "refreshCodex" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "codex"]) == 0

    print(
        f"[PASS] Brick 126 v5.1.0 Living Codex Control Plane (Suite 144): "
        f"codex=200 (K_nine={codex_snap['kernel_geometric_integrity_k']:.4f}, "
        f"H5={codex_snap['fivefold_heart_balance_h5']:.4f}, "
        f"IA_kernel={codex_snap['kernel_ia_vs_best_baseline']:.4f}, "
        f"stages=9/9, unified=3/3), cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
