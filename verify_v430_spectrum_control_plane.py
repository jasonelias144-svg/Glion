"""Verification Suite 125: Brick 107 — Glion v4.3.0 Unified Philosophical Spectrum Control Plane (/spectrum) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import PhilosophicalSpectrumSynthesizer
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
    snap = PhilosophicalSpectrumSynthesizer.run_demo_snapshot()
    assert snap["unified_spectrum_coherence"] >= 0.90
    assert snap["spectrum_ia_ratio"] >= 2.70

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        spectrum_summary=snap,
    )
    url = server.start()
    try:
        # 1. GET /spectrum
        payload = _get_json(f"{url}/spectrum")
        assert payload["model_name"] == "Glion"
        assert payload["spectrum"]["bridge_insights_synthesized"] == 3
        assert payload["spectrum"]["shared_lake_engrams_total"] >= 24

        # 2. Live POST /spectrum/synthesize
        live = _post_json(f"{url}/spectrum/synthesize", {"session_id": "live_v43_spectrum"})
        assert live["model_name"] == "Glion"
        spec = live["spectrum"]
        assert spec["session_id"] == "live_v43_spectrum"
        assert spec["unified_spectrum_coherence"] >= 0.90
        assert spec["aporia_permanently_open"] is True
        assert spec["spectrum_hazards_vetoed"] == 2
        assert spec["external_monologue_leaks"] == 0

        # 3. Dashboard HTML check
        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/spectrum" in html and "refreshSpectrum" in html
    finally:
        server.stop()

    assert ArenaCliRunner.run_cli(["--mode", "spectrum"]) == 0

    print(
        f"[PASS] Brick 107 v4.3.0 Unified Philosophical Spectrum Control Plane (Suite 125): "
        f"get=200, live_synth=200 (S_spec={spec['unified_spectrum_coherence']:.4f}, "
        f"IA_spec={spec['spectrum_ia_ratio']:.4f}, engrams={spec['shared_lake_engrams_total']}), "
        f"cli_rc=0, leaks=0"
    )


if __name__ == "__main__":
    main()
