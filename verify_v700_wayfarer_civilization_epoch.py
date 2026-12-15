"""Verification Suite 198: Brick 181 — Full-Stack Live Wayfarer Multiverse Civilization Epoch."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_civilization_epoch import (
    WayfarerCivilizationEpochEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = WayfarerCivilizationEpochEngine(db_path=Path(tmp) / "civilization_epoch.sqlite3")
        try:
            rep = eng.run_civilization_epoch()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.live_surfaces_concurrent == 7
    assert rep.shell_nodes_online == 4
    assert rep.treaty_cosignatures_verified == 4
    assert rep.cultural_board_replies >= 3
    assert rep.healthz_initial_200 is True
    assert rep.metrics_up_verified is True
    assert rep.tamper_attack_422_blocked is True
    assert rep.hard_partition_healthz_503 is True
    assert rep.partition_failover_hops == 2
    assert rep.partition_healed_rev3_3h is True
    assert rep.healthz_recovered_200 is True
    assert rep.online_snapshot_sha256_verified is True
    assert rep.reef_visit_generation == 2
    assert rep.reef_chno_conserved is True
    assert rep.juvenile_g1_probes_passed == 4
    assert rep.juvenile_zero_forgetting is True
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.civilization_epoch_integrity_e == 1.0
    assert rep.civilization_epoch_ia >= 4.5
    assert d["juvenile_zero_forgetting"] is True

    print(
        f"[PASS] Brick 181 Full-Stack Live Wayfarer Civilization Epoch (Suite 198): "
        f"surfaces={rep.live_surfaces_concurrent} nodes={rep.shell_nodes_online}/4 treaty={rep.treaty_cosignatures_verified}/4 | "
        f"tamper_422={rep.tamper_attack_422_blocked} healthz=(200->503:{rep.hard_partition_healthz_503}->200:{rep.healthz_recovered_200}) | "
        f"failover={rep.partition_failover_hops}h healed_rev3={rep.partition_healed_rev3_3h} | "
        f"snap={rep.online_snapshot_sha256_verified} reef_gen={rep.reef_visit_generation} juv={rep.juvenile_g1_probes_passed}/4 | "
        f"E_civ={rep.civilization_epoch_integrity_e:.4f} | IA={rep.civilization_epoch_ia:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
    )


if __name__ == "__main__":
    main()
