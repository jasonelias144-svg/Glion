"""Verification Suite 188: Brick 171 — 4-World Federated Mesh & Multi-Hop Shell/1 Topology."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_four_world_mesh import WayfarerFourWorldMeshEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite188_") as tmpdir:
        db_path = Path(tmpdir) / "four_world_mesh.sqlite3"
        engine = WayfarerFourWorldMeshEngine(db_path=db_path)
        try:
            rep = engine.run_four_world_mesh_suite()
        finally:
            engine.close()

        assert rep.nodes_online == 4
        assert rep.manifests_ed25519_verified == 4
        assert rep.seams_bound_http_200 == 4
        assert rep.primary_multi_hop_count == 3
        assert rep.primary_path_reached_reed is True
        assert rep.revoked_seam_returned_409 is True
        assert rep.failover_rerouted_hops == 2
        assert rep.failover_reached_reed is True
        assert rep.motif_delivered_both_paths is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.mesh_integrity_m >= 0.99
        assert rep.mesh_ia_vs_static_hub >= 2.0

        print(
            f"[PASS] Brick 171 4-World Federated Mesh & Multi-Hop Shell/1 (Suite 188): "
            f"nodes={rep.nodes_online}/4 | manifests={rep.manifests_ed25519_verified}/4 | seams={rep.seams_bound_http_200}/4 | "
            f"primary_hops={rep.primary_multi_hop_count} (reed={rep.primary_path_reached_reed}) | "
            f"revoked_409={rep.revoked_seam_returned_409} | failover_hops={rep.failover_rerouted_hops} (reed={rep.failover_reached_reed}) | "
            f"M_mesh={rep.mesh_integrity_m:.4f} | IA={rep.mesh_ia_vs_static_hub:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
