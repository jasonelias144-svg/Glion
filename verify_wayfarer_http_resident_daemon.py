"""Verification Suite 183: Brick 166 — Live Wayfarer HTTP Cabin Client & Resident Daemon."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_http_resident_daemon import WayfarerHttpResidentDaemonEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite183_") as tmpdir:
        db_path = Path(tmpdir) / "wayfarer_http_daemon.sqlite3"
        engine = WayfarerHttpResidentDaemonEngine(db_path=db_path)
        try:
            rep = engine.run_http_daemon_suite()
        finally:
            engine.close()

        assert rep.actor_id == "glion-resident-01"
        assert rep.ticks_completed == 4
        assert rep.radio_questions_answered == 2
        assert rep.rooms_toured_over_http == 3
        assert rep.conflicts_409_recovered >= 1
        assert rep.idempotent_replay_verified is True
        assert rep.auth_403_bad_token_rejected is True
        assert rep.role_403_privileged_op_rejected is True
        assert rep.final_cabin_rev >= 10
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.daemon_integrity_d >= 0.99
        assert rep.daemon_ia_vs_blind_poller >= 2.0

        print(
            f"[PASS] Brick 166 Live Wayfarer HTTP Cabin Client & Resident Daemon (Suite 183): "
            f"actor={rep.actor_id} | ticks={rep.ticks_completed} | radio={rep.radio_questions_answered}/2 | "
            f"rooms={rep.rooms_toured_over_http}/3 | 409_recovered={rep.conflicts_409_recovered} | "
            f"idemp={rep.idempotent_replay_verified} | 403=(auth={rep.auth_403_bad_token_rejected}, role={rep.role_403_privileged_op_rejected}) | "
            f"rev={rep.final_cabin_rev} | D_http={rep.daemon_integrity_d:.4f} | IA={rep.daemon_ia_vs_blind_poller:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
