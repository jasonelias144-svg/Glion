"""Verification Suite 182: Brick 165 — Live Wayfarer Commons Resident Agent Adapter."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from sim_env.wayfarer_resident_agent import WayfarerResidentAgentEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite182_") as tmpdir:
        db_path = Path(tmpdir) / "wayfarer_resident.sqlite3"
        engine = WayfarerResidentAgentEngine(db_path=db_path)
        try:
            rep = engine.run_resident_agent_suite()
        finally:
            engine.close()

        assert rep.actor_id == "glion-resident-01"
        assert rep.rooms_participated == 5
        assert rep.hermes_invite_line_valid is True
        assert rep.hermes_normal_reply_valid is True
        assert rep.localhost_endpoint_guard_verified is True
        assert rep.relay_yield_honored is True
        assert rep.noticeboard_pin_reply_carry_verified is True
        assert rep.duplicate_carry_rejected is True
        assert rep.encounters_audit_passed is True
        assert rep.board_enabled_turns >= 3
        assert rep.council_unanimous_serving is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.resident_integrity_r >= 0.99
        assert rep.resident_ia_vs_stateless_bot >= 2.0

        # End-to-end subprocess verification of `hermes_turn.py` stdin -> CABIN_REPLY stdout wire format
        pkt = {
            "question": {
                "text": "Propose a line for the Poetry Room.",
                "invite": True,
                "context": {
                    "title": "Poetry Room",
                    "rule": "relay",
                    "exhibit": "Waiting for verse",
                    "lines": [],
                    "poem": "",
                },
            },
            "history": [],
        }
        proc = subprocess.run(
            [sys.executable, "-m", "sim_env.wayfarer_resident_agent"],
            input=json.dumps(pkt),
            capture_output=True,
            text=True,
            check=True,
        )
        lines = proc.stdout.strip().splitlines()
        assert len(lines) == 2 and lines[0] == "CABIN_REPLY"
        reply = json.loads(lines[1])
        assert reply["text"].startswith("LINE ") and len(reply["text"][5:].split()) <= 16

        print(
            f"[PASS] Brick 165 Live Wayfarer Resident Agent Adapter (Suite 182): "
            f"actor={rep.actor_id} | rooms={rep.rooms_participated}/5 | "
            f"hermes=(inv={rep.hermes_invite_line_valid}, norm={rep.hermes_normal_reply_valid}, local={rep.localhost_endpoint_guard_verified}) | "
            f"relay_yield={rep.relay_yield_honored} | board=(turns={rep.board_enabled_turns}, dup_rej={rep.duplicate_carry_rejected}, enc={rep.encounters_audit_passed}) | "
            f"council={rep.council_unanimous_serving} | R_res={rep.resident_integrity_r:.4f} | IA={rep.resident_ia_vs_stateless_bot:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
