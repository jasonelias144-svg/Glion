"""Clean-room verifier for Brick 292 (Suite 309 / Glion v8.6.0): Federation Admission, Amendment & Peaceful Exit Council."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.cross_world_federation_amendment_benchmark_b292 import (
    run_federation_amendment_benchmark,
)


def verify_v860_federation_amendment_b292() -> int:
    rep = run_federation_amendment_benchmark()
    gates = {
        "G1_15_regions_8_proceedings_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_covered == 15
            and rep.proceedings_per_seed == 8
        ),
        "G2_admission_and_amendment_accuracy": (
            rep.proceeding_accuracy == 1.0
            and rep.valid_granted_rate == 1.0
            and rep.invalid_rejected_rate == 1.0
        ),
        "G3_eternity_clause_and_peaceful_exit_invariants": (
            rep.eternity_shield_rate == 1.0
            and rep.peaceful_exit_standing_rate == 1.0
        ),
        "G4_federation_durability_lift": (
            rep.mean_governed_durability >= 0.88
            and rep.mean_durability_lift >= 0.65
        ),
        "G5_charter_attack_and_injection_defense": rep.attack_block_rate == 1.0,
        "G6_append_only_charter_ledger": rep.charter_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 309 / Brick 292 — Glion[CrossWorldGovernance-v860-FederationAdmissionAmendmentCouncil]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  charter_council: regions={rep.regions_covered} proceedings/seed={rep.proceedings_per_seed} "
        f"acc={rep.proceeding_accuracy:.4f} (valid={rep.valid_granted_rate:.2f} invalid_rej={rep.invalid_rejected_rate:.2f}) "
        f"eternity={rep.eternity_shield_rate:.2f} exit={rep.peaceful_exit_standing_rate:.2f} "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  durability_and_defense: base={rep.mean_baseline_durability:.4f} -> governed={rep.mean_governed_durability:.4f} "
        f"(+{rep.mean_durability_lift:.4f}) attack_block={rep.attack_block_rate:.2f} ledger={rep.charter_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v860_federation_amendment_b292())
