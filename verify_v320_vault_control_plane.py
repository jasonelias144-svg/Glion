"""Verification Suite 100: Brick 82 — Glion v3.2.0 Century Milestone Vault Control Plane (/vault) & CLI."""

from __future__ import annotations

import json
import urllib.request

from model_avatar import OrganismCheckpointVault
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    snap = OrganismCheckpointVault.run_demo_snapshot()
    assert snap["engram_merkle_root_match"] is True
    assert snap["tampered_mastery_blocked"] is True
    assert snap["erased_engram_blocked"] is True
    assert snap["wrong_key_blocked"] is True
    assert snap["continuity_ia_ratio"] > 1.3
    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    server = ControlPlaneServer(
        ArenaCliRunner.build_default_bridge(),
        port=0,
        vault_summary=snap,
    )
    url = server.start()
    try:
        with urllib.request.urlopen(f"{url}/vault", timeout=5) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert payload["vault"]["engram_merkle_root_match"] is True
        assert payload["vault"]["continuity_ia_ratio"] == snap["continuity_ia_ratio"]
        assert payload["vault"]["sandbox_truth_leaks"] == 0
        assert payload["vault"]["external_monologue_leaks"] == 0

        with urllib.request.urlopen(f"{url}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        assert "/vault" in html and "refreshVault" in html
    finally:
        server.stop()

    rc = ArenaCliRunner.run_cli(["--mode", "vault"])
    assert rc == 0

    print(
        f"[PASS] Brick 82 v3.2.0 Century Milestone Vault Control Plane (Suite 100): "
        f"root_match={snap['engram_merkle_root_match']}, "
        f"engrams={snap['week1_engrams_sealed']}->{snap['restored_engrams_count']}->{snap['week2_restored_engrams']}, "
        f"week2_mastery={snap['week2_restored_mastery']:.3f} vs cold={snap['week2_cold_mastery']:.3f} "
        f"(IA_cont={snap['continuity_ia_ratio']:.4f}), http_vault=200, cli_rc=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
