"""Verification Suite 178: Brick 161 — Wayfarer Commons Native Room Bridge & Office Replay."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_commons_bridge import WayfarerCommonsBridgeEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite178_") as tmpdir:
        db_path = Path(tmpdir) / "wayfarer_bridge.sqlite3"
        engine = WayfarerCommonsBridgeEngine(db_path=db_path)
        try:
            rep = engine.run_wayfarer_integration_suite()
        finally:
            engine.close()

        assert rep.template_id == "glion-biome-reef@1"
        assert rep.room_kind == "glion-biome-reef-v1"
        assert rep.menu_within_limit_12 is True
        assert rep.committed_commands == 10
        assert rep.room_steps_completed == 5
        assert rep.meiotic_generation_reached == 2
        assert rep.invalid_choice_rejected is True
        assert rep.stale_revision_rejected is True
        assert rep.duplicate_request_idempotent is True
        assert rep.relay_solo_turn_rejected is True
        assert rep.observe_non_mutating is True
        assert rep.elemental_conservation_exact is True
        assert rep.office_ledger_cold_replay_exact is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.wayfarer_integrity_w >= 0.99
        assert rep.wayfarer_ia_vs_stateful_ad_hoc >= 2.0

        print(
            f"[PASS] Brick 161 Wayfarer Commons Native Room Bridge (Suite 178): "
            f"template={rep.template_id} | cmds={rep.committed_commands} (steps={rep.room_steps_completed}, "
            f"gen={rep.meiotic_generation_reached}) | guards=(inv={rep.invalid_choice_rejected}, "
            f"stale={rep.stale_revision_rejected}, dup={rep.duplicate_request_idempotent}, "
            f"relay={rep.relay_solo_turn_rejected}, obs={rep.observe_non_mutating}) | "
            f"conserved={rep.elemental_conservation_exact} | replay_exact={rep.office_ledger_cold_replay_exact} | "
            f"W_wf={rep.wayfarer_integrity_w:.4f} | IA={rep.wayfarer_ia_vs_stateful_ad_hoc:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
