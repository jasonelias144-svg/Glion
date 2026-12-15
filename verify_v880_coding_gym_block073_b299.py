"""Clean-room verifier for Brick 299 (Suite 316 / Glion v8.8.0): Coding Gym BLOCK-073 AdaptiveThermalCommonsGrid."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block073_thermal_grid_benchmark_b299 import (
    run_coding_gym_block073_benchmark,
)


def verify_v880_coding_gym_block073_b299() -> int:
    rep = run_coding_gym_block073_benchmark()
    gates = {
        "G1_charter_ingested_and_73_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 72
            and rep.active_blocks_after_deploy == 73
            and rep.regions_covered == 15
        ),
        "G2_coding_gym_pipeline_and_zero_blackouts": (
            rep.min_gym_stages_passed == 4
            and rep.total_blackouts == 0
            and rep.corridor_balance_rate == 1.0
        ),
        "G3_corrective_reserve_floor_all_15_regions": rep.min_region_reserve >= 0.25,
        "G4_thermal_grid_stability_lift": (
            rep.mean_governed_thermal_stability >= 0.90
            and rep.mean_thermal_lift >= 0.65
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
    print(f"Suite 316 / Brick 299 — Glion[CodingGym-v880-Block073-AdaptiveThermalCommonsGrid]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  gym_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"stages={rep.min_gym_stages_passed}/4 regions={rep.regions_covered} epochs/seed={rep.epochs_per_seed} "
        f"blackouts={rep.total_blackouts} min_res={rep.min_region_reserve:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  thermal_and_defense: base={rep.mean_baseline_thermal_stability:.4f} -> governed={rep.mean_governed_thermal_stability:.4f} "
        f"(+{rep.mean_thermal_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v880_coding_gym_block073_b299())
