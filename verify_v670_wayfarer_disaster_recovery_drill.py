"""Verification Suite 192: Brick 175 — Live Disaster Recovery, Snapshot Rollback & Key-Rotation Drill."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_disaster_recovery_drill import (
    WayfarerDisasterRecoveryDrillEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = WayfarerDisasterRecoveryDrillEngine(db_path=Path(tmp) / "dr_drill.sqlite3")
        try:
            rep = eng.run_disaster_recovery_drill()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.pre_disaster_revision == 5
    assert rep.pre_disaster_generation == 2
    assert len(rep.snapshot_sealed_sha256) == 16
    assert rep.live_db_corruption_detected is True
    assert rep.tampered_snapshot_rejected is True
    assert rep.zero_loss_restore_verified is True
    assert rep.replay_sha256_bit_identical is True
    assert rep.chno_conserved_after_restore is True
    assert rep.gen1_retired_returned_409 is True
    assert rep.gen2_key_distinct_verified is True
    assert rep.gen2_seam_rebound_302 is True
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.dr_integrity_d == 1.0
    assert rep.dr_ia_vs_unverified_recovery >= 3.0
    assert d["replay_sha256_bit_identical"] is True

    print(
        f"[PASS] Brick 175 Live Disaster Recovery & Key-Rotation Drill (Suite 192): "
        f"rev={rep.pre_disaster_revision} gen={rep.pre_disaster_generation} snap={rep.snapshot_sealed_sha256} | "
        f"corrupt_det={rep.live_db_corruption_detected} tamper_rej={rep.tampered_snapshot_rejected} | "
        f"restore_exact={rep.replay_sha256_bit_identical} chno={rep.chno_conserved_after_restore} | "
        f"key_rot=(gen1_409={rep.gen1_retired_returned_409}, gen2_302={rep.gen2_seam_rebound_302}) | "
        f"D_dr={rep.dr_integrity_d:.4f} | IA={rep.dr_ia_vs_unverified_recovery:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
    )


if __name__ == "__main__":
    main()
