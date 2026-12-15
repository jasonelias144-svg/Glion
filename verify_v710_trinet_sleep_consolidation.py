"""Verification Suite 202: Brick 185 — Glion-TriNet Circadian Wake-Sleep Consolidation (`F_fast -> W_base`)."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.glion_trinet_sleep_consolidation import (
    GlionTriNetSleepConsolidationEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = GlionTriNetSleepConsolidationEngine(db_path=Path(tmp) / "trinet_sleep.sqlite3")
        try:
            rep = eng.run_sleep_consolidation_suite()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.days_completed == 3
    assert rep.sleep_cycles_executed == 3
    assert rep.residual_error_enabled is True
    assert rep.ffast_fully_dissolved_each_sleep is True
    assert rep.wbase_norm_growth_verified is True
    assert rep.zero_forgetting_all_3_days is True
    assert rep.consolidated_3day_retention_mean > rep.unconsolidated_control_mean
    assert rep.sleep_consolidation_ia > 1.25
    assert rep.bicameral_asymmetry_verified is True
    assert rep.bicameral_slow_delta_norm > rep.bicameral_fast_delta_norm > 0.0
    assert rep.poison_traces_blocked == 1
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.sleep_integrity_s == 1.0
    assert len(rep.report_sha256_short) == 16
    assert d["sleep_integrity_s"] == 1.0

    print(
        f"[PASS] Brick 185 Glion-TriNet Wake-Sleep Consolidation (Suite 202): "
        f"days={rep.days_completed}/3 sleeps={rep.sleep_cycles_executed}/3 | "
        f"retention={rep.unconsolidated_control_mean:.4f}->{rep.consolidated_3day_retention_mean:.4f} "
        f"(IA_sleep={rep.sleep_consolidation_ia:.4f}, zero_forget={rep.zero_forgetting_all_3_days}) | "
        f"bicameral_delta=(slow={rep.bicameral_slow_delta_norm:.4f} > fast={rep.bicameral_fast_delta_norm:.4f}) | "
        f"poison_blocked={rep.poison_traces_blocked}/1 | S_sleep={rep.sleep_integrity_s:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks} | sha={rep.report_sha256_short}"
    )


if __name__ == "__main__":
    main()
