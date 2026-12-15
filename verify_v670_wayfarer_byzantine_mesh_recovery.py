"""Verification Suite 190: Brick 173 — Adversarial Partition & Byzantine Seam-Recovery Benchmark."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_byzantine_mesh_recovery import (
    WayfarerByzantineMeshRecoveryEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = WayfarerByzantineMeshRecoveryEngine(db_path=Path(tmp) / "byzantine_mesh.sqlite3")
        try:
            rep = eng.run_byzantine_recovery_benchmark()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.nodes_online == 4
    assert rep.seams_bound_initial == 4
    assert rep.tampered_envelope_rejected_422 is True
    assert rep.rogue_hijack_rejected is True
    assert rep.hard_partition_detected is True
    assert rep.partition_failover_hops == 2
    assert rep.partition_failover_reached_reed is True
    assert rep.stale_rev1_replay_rejected is True
    assert rep.partition_healed_rev3_bound is True
    assert rep.healed_primary_hops == 3
    assert rep.healed_primary_reached_reed is True
    assert rep.byzantine_faults_survived == 5
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.byzantine_recovery_b == 1.0
    assert rep.byzantine_ia_vs_naive_hub >= 3.0
    assert d["byzantine_faults_survived"] == 5

    print(
        f"[PASS] Brick 173 Adversarial Partition & Byzantine Seam-Recovery (Suite 190): "
        f"faults={rep.byzantine_faults_survived}/5 | tamper_422={rep.tampered_envelope_rejected_422} | "
        f"hijack_blocked={rep.rogue_hijack_rejected} | partition_failover={rep.partition_failover_hops}h | "
        f"stale_replay_blocked={rep.stale_rev1_replay_rejected} | rev3_healed={rep.partition_healed_rev3_bound} ({rep.healed_primary_hops}h) | "
        f"B_rec={rep.byzantine_recovery_b:.4f} | IA={rep.byzantine_ia_vs_naive_hub:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
    )


if __name__ == "__main__":
    main()
