"""Verification Suite 50: Inter-Glion Networked HTTP Federation Mesh, HMAC Auth & 503 Outage Resilience."""

from __future__ import annotations

from sim_env import HttpGlionFederationMesh


def main() -> None:
    res = HttpGlionFederationMesh.run_live_mesh_scenario(levels=4, seed=42)

    assert res["levels_solved"] == 4
    assert res["outage_survived"] is True
    assert res["wirehead_rejected_by"] == 3
    assert res["forged_hmac_blocked"] == 2
    assert res["firewall_isolated_blocked"] == 2
    assert res["node2_reflexes"] == 4
    assert res["node3_reflexes"] == 3  # missed L3 during its simulated 503 outage, recovered on L4

    print(
        f"[PASS] Glion HTTP Peer Federation Mesh: levels=L1..L{res['levels_solved']} | "
        f"outage_503_survived={res['outage_survived']} | wirehead_rejected={res['wirehead_rejected_by']}/3 | "
        f"forged_hmac_blocked={res['forged_hmac_blocked']} | firewall_blocked={res['firewall_isolated_blocked']} | "
        f"distilled_reflexes=(node2={res['node2_reflexes']}, node3={res['node3_reflexes']})"
    )
    print("All Glion Inter-Glion HTTP Federation Mesh checks passed.")


if __name__ == "__main__":
    main()
