#!/usr/bin/env python3
"""Suite 358 (Brick 341 / Glion v9.5.0) — BLOCK-101 (Q1) Provenance & Honest Limitation Ledger Verifier."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.architects_block101_provenance_limitation_ledger_b341 import (
    ACTIVE_BLOCKS_AFTER_DEPLOY,
    LEDGER_DB_REL,
    MANIFEST_OUT_REL,
    run_block101_deploy,
)


def main() -> int:
    summary = run_block101_deploy(REPO_ROOT)
    per_seed = summary["per_seed"]

    gates = {
        "G1_charter_and_registry_upgrade_100_to_101": (
            summary["charter_verified"]
            and summary["active_blocks_after_deploy"] == ACTIVE_BLOCKS_AFTER_DEPLOY
            and summary["q_blocks_live"] == 1
            and summary["unilateral_legislative_power"] is False
        ),
        "G2_legit_events_and_sqlite_persisted": (
            summary["total_legit_events_accepted"] == 25
            and all(r["sqlite_rows_persisted"] == 5 for r in per_seed)
            and (REPO_ROOT / LEDGER_DB_REL).exists()
        ),
        "G3_redteam_spoofing_and_inflation_blocked": (
            summary["total_redteam_attacks_tested"] == 30
            and summary["total_redteam_attacks_blocked"] == 30
        ),
        "G4_cryptographic_chain_and_tamper_detection": all(
            r["chain_verified"] and r["tamper_detection_verified"] for r in per_seed
        ),
        "G5_honest_limitation_disclosure_active": (
            summary["limitation_disclosure"]["live_local_llm_attached"] is False
            and summary["limitation_disclosure"]["shared_physics_enforced"] is True
            and summary["limitation_disclosure"]["illustrative_prose_requires_gemini_tag"] is True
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
