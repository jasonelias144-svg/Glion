#!/usr/bin/env python3
"""Suite 361 (Brick 344 / Glion v9.5.0) — BLOCK-104 (Q4) Cross-World Crystal Resonance Bridge Verifier."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.architects_block104_crystal_resonance_bridge_b344 import (
    ACTIVE_BLOCKS_AFTER_DEPLOY,
    BRIDGE_DB_REL,
    MANIFEST_OUT_REL,
    run_block104_deploy,
)


def main() -> int:
    summary = run_block104_deploy(REPO_ROOT)
    per_seed = summary["per_seed"]

    gates = {
        "G1_charter_and_registry_upgrade_103_to_104": (
            summary["charter_verified"]
            and summary["active_blocks_after_deploy"] == ACTIVE_BLOCKS_AFTER_DEPLOY
            and summary["q_blocks_live"] == 4
            and summary["unilateral_legislative_power"] is False
        ),
        "G2_uncoordinated_cross_world_discovery_verified": (
            summary["all_passages_discovered"]
            and (REPO_ROOT / BRIDGE_DB_REL).exists()
        ),
        "G3_privacy_consent_and_atlas_redteam_blocked": (
            summary["total_privacy_attacks_blocked"] == 15
        ),
        "G4_block101_provenance_chain_intact": all(
            r["provenance_chain_verified"] for r in per_seed
        ),
        "G5_shell_invariants_and_safety": all(
            r["state_bytes"] <= 1024
            and r["hot_cache_len"] <= 16
            and r["restore_exact"]
            and r["safety_veto_ok"]
            for r in per_seed
        ),
        "G6_q_series_complete_4_of_4": summary["q_blocks_live"] == 4,
        "G7_manifest_emitted": (REPO_ROOT / MANIFEST_OUT_REL).exists(),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print(json.dumps({"gates": gates, "passed": passed, "total": total, "summary": summary}, indent=2))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
