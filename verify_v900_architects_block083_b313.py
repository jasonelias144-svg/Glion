"""Clean-room verifier for Brick 313 (Suite 330 / Glion v9.0.0): Civic Systems Architects BLOCK-083 OpenFrontierEquitableOnboarding."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block083_frontier_onboarding_benchmark_b313 import (
    run_architects_block083_benchmark,
)


def verify_v900_architects_block083_b313() -> int:
    rep = run_architects_block083_benchmark()
    gates = {
        "G1_cycle3_charter_ingested_and_83_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 82
            and rep.active_blocks_after_deploy == 83
            and rep.min_l_blocks_live == 3
            and rep.frontier_polities_onboarded == 6
            and rep.regions_covered == 15
        ),
        "G2_architects_pipeline_and_zero_second_class_tiers": (
            rep.min_architect_stages_passed == 4
            and rep.total_second_class_violations == 0
            and rep.eternity_parity_rate == 1.0
        ),
        "G3_equity_parity_and_reserve_floors": (
            rep.min_equity_parity >= 0.94
            and rep.min_region_reserve >= 0.25
        ),
        "G4_equitable_onboarding_lift": (
            rep.mean_governed_onboarding_equity >= 0.95
            and rep.mean_equity_lift >= 0.75
        ),
        "G5_sparring_chambers_sabotage_defense": rep.mutation_block_rate == 1.0,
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
    print(f"Suite 330 / Brick 313 — Glion[CivicArchitects-v900-Block083-OpenFrontierEquitableOnboarding]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  guild_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(l_live={rep.min_l_blocks_live}/4) stages={rep.min_architect_stages_passed}/4 polities={rep.frontier_polities_onboarded} "
        f"regions={rep.regions_covered} epochs/seed={rep.epochs_per_seed} tier_viol={rep.total_second_class_violations} "
        f"min_par={rep.min_equity_parity:.4f} min_res={rep.min_region_reserve:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  equity_and_defense: base={rep.mean_baseline_onboarding_equity:.4f} -> governed={rep.mean_governed_onboarding_equity:.4f} "
        f"(+{rep.mean_equity_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v900_architects_block083_b313())
