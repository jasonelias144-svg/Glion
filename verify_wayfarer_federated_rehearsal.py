"""Verification Suite 186: Brick 169 — Multi-World Live Federated Rehearsal."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_federated_rehearsal import WayfarerFederatedRehearsalEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite186_") as tmpdir:
        db_path = Path(tmpdir) / "federated_rehearsal.sqlite3"
        engine = WayfarerFederatedRehearsalEngine(db_path=db_path)
        try:
            rep = engine.run_federated_rehearsal()
        finally:
            engine.close()

        assert rep.edition == "glion-federated-rehearsal-01"
        assert rep.concurrent_residents == 3
        assert rep.shell_manifests_verified == 2
        assert rep.shell_seam_http_200_bound is True
        assert rep.shell_visit_http_302_verified is True
        assert rep.cabin_http_rev >= 9
        assert rep.cabin_radio_answered == 2
        assert rep.cabin_conflicts_409_recovered >= 1
        assert rep.cabin_encounters_audit_passed is True
        assert rep.world_visits_foley_sealed is True
        assert rep.world_visits_reef_generation >= 2
        assert rep.world_visits_chno_conserved is True
        assert rep.world_visits_replay_exact is True
        assert rep.rehearsal_verify_py_passed is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.rehearsal_integrity_h >= 0.99
        assert rep.rehearsal_ia_vs_isolated_mocks >= 2.0

        print(
            f"[PASS] Brick 169 Multi-World Live Federated Rehearsal (Suite 186): "
            f"edition={rep.edition} | residents={rep.concurrent_residents} | "
            f"shell=(manifests={rep.shell_manifests_verified}/2, 200={rep.shell_seam_http_200_bound}, 302={rep.shell_visit_http_302_verified}) | "
            f"cabin=(rev={rep.cabin_http_rev}, radio={rep.cabin_radio_answered}/2, 409_rec={rep.cabin_conflicts_409_recovered}, enc={rep.cabin_encounters_audit_passed}) | "
            f"visits=(foley={rep.world_visits_foley_sealed}, reef_gen={rep.world_visits_reef_generation}, chno={rep.world_visits_chno_conserved}) | "
            f"verify_py={rep.rehearsal_verify_py_passed} | H_reh={rep.rehearsal_integrity_h:.4f} | IA={rep.rehearsal_ia_vs_isolated_mocks:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
