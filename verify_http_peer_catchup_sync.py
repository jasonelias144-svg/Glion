"""Verification Suite 51: Self-Healing Catch-Up Reflex Synchronization After Peer HTTP 503 Outage."""

from __future__ import annotations

from sim_env import HttpGlionFederationMesh


def main() -> None:
    res = HttpGlionFederationMesh.run_live_mesh_scenario(levels=4, seed=42, run_catchup_sync=True)
    sync = res["sync_report"]

    assert sync is not None
    assert sync.recovering_peer == "glion_node_3"
    assert sync.donor_peer == "glion_node_2"
    assert sync.reflexes_before == 3
    assert sync.reflexes_after == 4
    assert sync.synced_challenges == ["glion_L003_planning"]
    assert sync.rejected_challenges == []
    assert res["node2_reflexes"] == 4
    assert res["node3_reflexes"] == 4

    print(
        f"[PASS] Glion Self-Healing Peer Sync: recovering={sync.recovering_peer} <- donor={sync.donor_peer} | "
        f"synced={sync.synced_challenges} | reflexes={sync.reflexes_before} -> {sync.reflexes_after} | "
        f"rejected={len(sync.rejected_challenges)}"
    )
    print("All Glion Self-Healing Catch-Up Reflex Sync checks passed.")


if __name__ == "__main__":
    main()
