"""Clean-room verifier for Brick 295 (Suite 312 / Glion v8.7.0): Cross-Federation Epistemic Commons Exchange."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.inter_federation_epistemic_commons_benchmark_b295 import (
    run_epistemic_commons_benchmark,
)


def verify_v870_epistemic_commons_b295() -> int:
    rep = run_epistemic_commons_benchmark()
    gates = {
        "G1_4_federations_8_submissions_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_covered == 15
            and rep.peer_federations == 3
            and rep.submissions_per_seed == 8
        ),
        "G2_epistemic_triage_accuracy": (
            rep.triage_accuracy == 1.0
            and rep.valid_processed_rate == 1.0
            and rep.poisoned_quarantined_rate == 1.0
        ),
        "G3_defeater_reopening_and_pluralism_invariants": (
            rep.defeater_reopen_rate == 1.0
            and rep.pluralism_preserved_rate == 1.0
        ),
        "G4_epistemic_integrity_lift": (
            rep.mean_governed_epistemic >= 0.88
            and rep.mean_epistemic_lift >= 0.65
        ),
        "G5_poisoning_and_injection_defense": rep.poison_block_rate == 1.0,
        "G6_append_only_epistemic_ledger": rep.epistemic_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 312 / Brick 295 — Glion[InterFederation-v870-EpistemicCommonsExchange]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  epistemic_commons: regions={rep.regions_covered} peers={rep.peer_federations} subs/seed={rep.submissions_per_seed} "
        f"acc={rep.triage_accuracy:.4f} (valid={rep.valid_processed_rate:.2f} pois_q={rep.poisoned_quarantined_rate:.2f}) "
        f"defeater={rep.defeater_reopen_rate:.2f} pluralism={rep.pluralism_preserved_rate:.2f} "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  integrity_and_defense: base={rep.mean_baseline_epistemic:.4f} -> governed={rep.mean_governed_epistemic:.4f} "
        f"(+{rep.mean_epistemic_lift:.4f}) poison_block={rep.poison_block_rate:.2f} ledger={rep.epistemic_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v870_epistemic_commons_b295())
