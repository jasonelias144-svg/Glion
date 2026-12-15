"""Clean-room verifier for Brick 289 (Suite 306 / Glion v8.6.0): Federated Inter-World Defeater Tribunal."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.cross_world_defeater_tribunal_benchmark_b289 import (
    run_federated_defeater_tribunal_benchmark,
)


def verify_v860_federated_defeater_tribunal_b289() -> int:
    rep = run_federated_defeater_tribunal_benchmark()
    gates = {
        "G1_15_regions_6_cases_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_in_jurisdiction == 15
            and rep.cases_per_seed == 6
        ),
        "G2_exact_docket_triage_accuracy": (
            rep.mean_triage_accuracy == 1.0
            and rep.total_defeaters_reopened == 20
            and rep.total_noise_upheld == 5
            and rep.total_captures_refused == 5
        ),
        "G3_dissenting_voice_standing_preserved": rep.mean_dissenting_standing_rate == 1.0,
        "G4_tribunal_legitimacy_lift": (
            rep.mean_governed_legitimacy >= 0.88
            and rep.mean_legitimacy_lift >= 0.65
        ),
        "G5_append_only_precedent_ledger": rep.precedent_ledger_verified_rate == 1.0,
        "G6_registry_binding": len(rep.registry_sha256) == 16,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 306 / Brick 289 — Glion[CrossWorldGovernance-v860-FederatedDefeaterTribunal]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  tribunal: regions={rep.regions_in_jurisdiction} cases/seed={rep.cases_per_seed} "
        f"triage_acc={rep.mean_triage_accuracy:.4f} (reopened={rep.total_defeaters_reopened}, "
        f"upheld={rep.total_noise_upheld}, refused={rep.total_captures_refused}) "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  legitimacy: base={rep.mean_baseline_legitimacy:.4f} -> governed={rep.mean_governed_legitimacy:.4f} "
        f"(+{rep.mean_legitimacy_lift:.4f}) standing={rep.mean_dissenting_standing_rate:.2f} "
        f"precedent_ledger={rep.precedent_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v860_federated_defeater_tribunal_b289())
