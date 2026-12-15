"""Verification Suite 187: Brick 170 — Multi-Edition Longitudinal Circadian Learning."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_longitudinal_editions import WayfarerLongitudinalEditionsEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite187_") as tmpdir:
        db_path = Path(tmpdir) / "wayfarer_longitudinal.sqlite3"
        engine = WayfarerLongitudinalEditionsEngine(db_path=db_path)
        try:
            rep = engine.run_longitudinal_editions_suite()
        finally:
            engine.close()

        assert rep.editions_completed == 3
        assert rep.baseline_edition1_generation == 1
        assert rep.consolidated_edition2_generation >= 4
        assert rep.consolidated_edition3_generation >= 4
        assert rep.cross_edition_generation_gain >= 3
        assert rep.retention_probes_passed_e2 == 4
        assert rep.retention_probes_passed_e3 == 4
        assert rep.retention_probes_total == 4
        assert rep.zero_catastrophic_forgetting is True
        assert rep.chno_conserved_all_editions is True
        assert rep.cold_restart_continuity_verified is True
        assert rep.total_episodes_archived == 60
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.longitudinal_integrity_l >= 0.99
        assert rep.longitudinal_ia_vs_amnesic_resident >= 3.0

        print(
            f"[PASS] Brick 170 Multi-Edition Longitudinal Circadian Learning (Suite 187): "
            f"editions={rep.editions_completed} | gen=(E1={rep.baseline_edition1_generation} -> E2={rep.consolidated_edition2_generation} -> E3={rep.consolidated_edition3_generation}, gain=+{rep.cross_edition_generation_gain}) | "
            f"retention=(E2={rep.retention_probes_passed_e2}/{rep.retention_probes_total}, E3={rep.retention_probes_passed_e3}/{rep.retention_probes_total}) | "
            f"chno={rep.chno_conserved_all_editions} | episodes={rep.total_episodes_archived} | "
            f"L_ed={rep.longitudinal_integrity_l:.4f} | IA={rep.longitudinal_ia_vs_amnesic_resident:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
