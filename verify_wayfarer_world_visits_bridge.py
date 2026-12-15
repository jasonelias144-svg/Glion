"""Verification Suite 184: Brick 167 — Cross-World `world_visits` Portal Bridge."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_world_visits_bridge import WayfarerWorldVisitsBridgeEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite184_") as tmpdir:
        db_path = Path(tmpdir) / "world_visits_bridge.sqlite3"
        engine = WayfarerWorldVisitsBridgeEngine(db_path=db_path)
        try:
            rep = engine.run_world_visits_suite()
        finally:
            engine.close()

        assert rep.foley_cut_sealed is True
        assert rep.foley_revision == 6
        assert rep.foley_replay_exact is True
        assert rep.glion_reef_visit_revision == 5
        assert rep.glion_reef_generation >= 2
        assert rep.glion_reef_chno_conserved is True
        assert rep.glion_reef_replay_exact is True
        assert rep.seat_conflict_rejected is True
        assert rep.idle_lease_expiry_verified is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.portal_integrity_p >= 0.99
        assert rep.portal_ia_vs_untracked_visit >= 2.0

        print(
            f"[PASS] Brick 167 Cross-World world_visits Portal Bridge (Suite 184): "
            f"foley=(sealed={rep.foley_cut_sealed}, rev={rep.foley_revision}, replay={rep.foley_replay_exact}) | "
            f"reef_visit=(rev={rep.glion_reef_visit_revision}, gen={rep.glion_reef_generation}, chno={rep.glion_reef_chno_conserved}, replay={rep.glion_reef_replay_exact}) | "
            f"seat_guard={rep.seat_conflict_rejected} | lease_exp={rep.idle_lease_expiry_verified} | "
            f"P_port={rep.portal_integrity_p:.4f} | IA={rep.portal_ia_vs_untracked_visit:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
