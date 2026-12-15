"""Clean-room verifier for Brick 307 (Suite 324 / Glion v8.9.0): Coding Gym BLOCK-079 CounterCyclicalCommonsBuffer."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block079_commons_buffer_benchmark_b307 import (
    run_coding_gym_block079_benchmark,
)


def verify_v890_coding_gym_block079_b307() -> int:
    rep = run_coding_gym_block079_benchmark()
    gates = {
        "G1_cycle2_charter_ingested_and_79_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 78
            and rep.active_blocks_after_deploy == 79
            and rep.min_k_blocks_live == 3
            and rep.regions_covered == 15
            and rep.peer_relays_linked == 3
        ),
        "G2_coding_gym_pipeline_and_zero_stockout_cascades": (
            rep.min_gym_stages_passed == 4
            and rep.total_stockout_cascades == 0
            and rep.damping_compliance_rate == 1.0
        ),
        "G3_buffer_damping_and_corrective_reserve_floors": (
            rep.min_buffer_damping >= 0.88
            and rep.min_region_reserve >= 0.25
        ),
        "G4_counter_cyclical_supply_stability_lift": (
            rep.mean_governed_supply_stability >= 0.90
            and rep.mean_supply_lift >= 0.70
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
    print(f"Suite 324 / Brick 307 — Glion[CodingGym-v890-Block079-CounterCyclicalCommonsBuffer]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  gym_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(k_live={rep.min_k_blocks_live}/4) stages={rep.min_gym_stages_passed}/4 regions={rep.regions_covered} "
        f"relays={rep.peer_relays_linked} epochs/seed={rep.epochs_per_seed} cascades={rep.total_stockout_cascades} "
        f"min_damp={rep.min_buffer_damping:.4f} min_res={rep.min_region_reserve:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  supply_and_defense: base={rep.mean_baseline_supply_stability:.4f} -> governed={rep.mean_governed_supply_stability:.4f} "
        f"(+{rep.mean_supply_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v890_coding_gym_block079_b307())
