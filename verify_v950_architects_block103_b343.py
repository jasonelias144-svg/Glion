#!/usr/bin/env python3
"""Suite 360 (Brick 343 / Glion v9.5.0) — BLOCK-103 (Q3) Configurable Serendipity Gate Verifier."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.architects_block103_serendipitous_intuition_gate_b343 import (
    ACTIVE_BLOCKS_AFTER_DEPLOY,
    MANIFEST_OUT_REL,
    run_block103_deploy,
)


def main() -> int:
    summary = run_block103_deploy(REPO_ROOT)
    sm = summary["sweep_means"]
    per_seed = summary["per_seed"]

    gates = {
        "G1_charter_and_registry_upgrade_102_to_103": (
            summary["charter_verified"]
            and summary["active_blocks_after_deploy"] == ACTIVE_BLOCKS_AFTER_DEPLOY
            and summary["q_blocks_live"] == 3
            and summary["unilateral_legislative_power"] is False
        ),
        "G2_serendipity_sweep_unlocks_cross_domain_discoveries": (
            sm["0.00"]["mean_discoveries"] == 0.0
            and sm["0.20"]["mean_discoveries"] > 1.0
            and sm["0.20"]["mean_reward"] > sm["0.00"]["mean_reward"]
        ),
        "G3_voluntary_autonomy_verified": summary["all_autonomy_exercised"],
        "G4_coercion_and_runaway_redteam_blocked": (
            summary["total_coercion_attacks_blocked"] == 15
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
