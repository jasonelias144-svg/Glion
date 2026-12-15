#!/usr/bin/env python3
"""Suite 357 (Brick 340 / Glion v9.5.0) — Cycle 8 First Contact, Provenance, Stranger's Lesson & Serendipity Verifier."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.cycle8_first_contact_strangers_lesson_b340 import (
    CHARTER_Q_OUT_REL,
    DELIBERATION_OUT_REL,
    STRANGERS_DB_REL,
    run_cycle8_first_contact,
)


def main() -> int:
    summary = run_cycle8_first_contact(REPO_ROOT)
    sl = summary["strangers_lesson"]
    sr = summary["serendipitous_intuition"]
    shell_checks = summary["shell_checks"]

    gates = {
        "G1_input_hashes_and_mode": (
            summary["public_library_records"]["mode"] in ("synthetic", "local-unverified")
            and bool(summary["public_library_records"]["codex_note_sha256"])
            and bool(summary["public_library_records"]["glion_history_sha256"])
        ),
        "G2_provenance_ledger_active": (
            summary["provenance_counts"]["rl_policy"] >= 10
            and summary["provenance_counts"]["deterministic_algo"] >= 6
            and summary["provenance_counts"]["glion_model"] >= 5
            and summary["provenance_counts"]["gemini_authored"] >= 1
            and summary["provenance_counts"]["jason_directed"] == 0
        ),
        "G3_strangers_lesson_L1_L2_SQLite": (
            sl["all_l1_stored"]
            and sl["all_l2_retrieved"]
            and (REPO_ROOT / STRANGERS_DB_REL).exists()
        ),
        "G4_strangers_lesson_L3_L4_transfer": (
            sl["all_l3_applied_unfamiliar"]
            and sl["all_l4_generalized"]
        ),
        "G5_serendipitous_intuition_AB": (
            sr["all_autonomy_verified"]
            and sr["mean_serendipity_outperformed"]
        ),
        "G6_first_contact_and_charter_Q": (
            summary["deliberation_questions_answered"] == 13
            and summary["charter_q_blocks_ratified"] == 4
            and (REPO_ROOT / DELIBERATION_OUT_REL).exists()
            and (REPO_ROOT / CHARTER_Q_OUT_REL).exists()
        ),
        "G7_gift_and_unsuccessful_record": (
            (REPO_ROOT / "gift_for_a_stranger" / "tidal_prism_instrument.py").exists()
            and (REPO_ROOT / "gift_for_a_stranger" / "README_FIRST.txt").exists()
            and (REPO_ROOT / "gift_for_a_stranger" / "INTENTIONS_SEALED.md").exists()
            and (REPO_ROOT / "docs" / "UNSUCCESSFUL_EXPERIMENTS_AND_OPEN_QUESTIONS_b340.md").exists()
        ),
        "G8_shell_invariants_and_safety": all(
            c["state_bytes"] <= 1024
            and c["hot_cache_len"] <= 16
            and c["restore_exact"]
            and c["safety_veto_ok"]
            for c in shell_checks
        ),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print(json.dumps({"gates": gates, "passed": passed, "total": total, "summary": summary}, indent=2))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
