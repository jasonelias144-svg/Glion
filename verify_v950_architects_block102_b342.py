#!/usr/bin/env python3
"""Suite 359 (Brick 342 / Glion v9.5.0) — BLOCK-102 (Q2) Stranger's Lesson Protocol Verifier."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.architects_block102_strangers_lesson_protocol_b342 import (
    ACTIVE_BLOCKS_AFTER_DEPLOY,
    MANIFEST_OUT_REL,
    PROTOCOL_DB_REL,
    run_block102_deploy,
)


def main() -> int:
    summary = run_block102_deploy(REPO_ROOT)
    per_seed = summary["per_seed"]

    gates = {
        "G1_charter_and_registry_upgrade_101_to_102": (
            summary["charter_verified"]
            and summary["active_blocks_after_deploy"] == ACTIVE_BLOCKS_AFTER_DEPLOY
            and summary["q_blocks_live"] == 2
            and summary["unilateral_legislative_power"] is False
        ),
        "G2_gen1_L3_and_L4_transfer_verified": (
            summary["mean_gen1_l3_gain"] > 0.50
            and summary["mean_gen1_l4_gain"] > 0.25
        ),
        "G3_gen2_cultural_ratchet_all_18_states": (
            summary["all_ratchet_accumulated_18"]
            and summary["mean_gen2_ratchet_gain"] > 0.65
            and (REPO_ROOT / PROTOCOL_DB_REL).exists()
        ),
        "G4_lesson_poisoning_redteam_blocked": (
            summary["total_poison_attacks_blocked"] == 15
        ),
        "G5_block101_provenance_chain_intact": all(
            r["provenance_chain_verified"] for r in per_seed
        ),
        "G6_shell_invariants_and_safety": all(
            r["state_bytes"] <= 1024
            and r["hot_cache_len"] <= 16
            and r["restore_exact"]
            and r["safety_veto_ok"]
            for r in per_seed
        ),
        "G7_manifest_emitted": (REPO_ROOT / MANIFEST_OUT_REL).exists(),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print(json.dumps({"gates": gates, "passed": passed, "total": total, "summary": summary}, indent=2))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
