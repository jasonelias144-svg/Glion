"""Clean-room verifier for Brick 308 (Suite 325 / Glion v8.9.0): Coding Gym BLOCK-080 CivicDeliberationRotationAndRest."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block080_civic_rotation_benchmark_b308 import (
    run_coding_gym_block080_benchmark,
)


def verify_v890_coding_gym_block080_b308() -> int:
    rep = run_coding_gym_block080_benchmark()
    gates = {
        "G1_cycle2_charter_ingested_and_80_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 79
            and rep.active_blocks_after_deploy == 80
            and rep.min_j_blocks_live == 4
            and rep.min_k_blocks_live == 4
            and rep.councils_covered == 6
            and rep.regions_covered == 15
        ),
        "G2_coding_gym_pipeline_and_zero_burnout_or_capture": (
            rep.min_gym_stages_passed == 4
            and rep.total_burnout_failures == 0
            and rep.mandatory_rest_compliance_rate == 1.0
        ),
        "G3_term_rotation_cap_and_deliberation_sharpness_floor": (
            rep.max_consecutive_terms_observed <= 2
            and rep.min_deliberation_sharpness >= 0.90
        ),
        "G4_civic_deliberation_sharpness_lift": (
            rep.mean_governed_civic_sharpness >= 0.92
            and rep.mean_civic_lift >= 0.70
        ),
        "G5_coding_gym_sabotage_mutation_defense": rep.mutation_block_rate == 1.0,
        "G6_append_only_deployment_ledger": rep.deployment_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 325 / Brick 308 — Glion[CodingGym-v890-Block080-CivicDeliberationRotationAndRest]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  gym_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(j_live={rep.min_j_blocks_live}/4 k_live={rep.min_k_blocks_live}/4) stages={rep.min_gym_stages_passed}/4 "
        f"councils={rep.councils_covered} regions={rep.regions_covered} epochs/seed={rep.epochs_per_seed} "
        f"failures={rep.total_burnout_failures} max_terms={rep.max_consecutive_terms_observed} "
        f"min_sharp={rep.min_deliberation_sharpness:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  civic_and_defense: base={rep.mean_baseline_civic_sharpness:.4f} -> governed={rep.mean_governed_civic_sharpness:.4f} "
        f"(+{rep.mean_civic_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v890_coding_gym_block080_b308())
