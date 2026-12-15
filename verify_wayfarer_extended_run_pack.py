"""Verification Suite 180: Brick 163 — Wayfarer Commons Extended-Run Integration Pack."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_extended_run_pack import WayfarerExtendedRunIntegrationEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite180_") as tmpdir:
        db_path = Path(tmpdir) / "wayfarer_extended_run.sqlite3"
        engine = WayfarerExtendedRunIntegrationEngine(db_path=db_path)
        try:
            rep = engine.run_extended_run_integration_suite()
        finally:
            engine.close()

        assert rep.schema_version == "wayfarer-commons-observed-edition/v1"
        assert rep.edition == "glion-wayfarer-soak-01"
        assert rep.templates_patch_verified is True
        assert rep.scheduled_bins == 24
        assert rep.observed_bins == 24
        assert rep.registered_residents == 12
        assert rep.total_decisions == 78
        assert rep.total_turn_rows == 87
        assert rep.cabin_events_replayed == 74
        assert rep.reef_final_generation >= 2
        assert rep.reef_elemental_conserved is True
        assert rep.replay_exact is True
        assert rep.shell_seam_visits_302 == 8
        assert rep.verify_py_passed is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.extended_run_integrity_e >= 0.99
        assert rep.extended_run_ia_vs_unbinned_dump >= 2.0

        print(
            f"[PASS] Brick 163 Wayfarer Extended-Run Integration Pack (Suite 180): "
            f"schema={rep.schema_version} | patch_ok={rep.templates_patch_verified} | "
            f"bins={rep.observed_bins}/{rep.scheduled_bins} | residents={rep.registered_residents} | "
            f"decisions={rep.total_decisions} | turns={rep.total_turn_rows} | "
            f"cabin_events={rep.cabin_events_replayed} | gen={rep.reef_final_generation} | "
            f"chno={rep.reef_elemental_conserved} | replay={rep.replay_exact} | "
            f"shell_302={rep.shell_seam_visits_302} | verify_py={rep.verify_py_passed} | "
            f"E_run={rep.extended_run_integrity_e:.4f} | IA={rep.extended_run_ia_vs_unbinned_dump:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
