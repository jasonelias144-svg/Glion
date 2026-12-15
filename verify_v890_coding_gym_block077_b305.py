"""Clean-room verifier for Brick 305 (Suite 322 / Glion v8.9.0): Coding Gym BLOCK-077 EcologicalCorridorRewildingMesh."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block077_eco_corridors_benchmark_b305 import (
    run_coding_gym_block077_benchmark,
)


def verify_v890_coding_gym_block077_b305() -> int:
    rep = run_coding_gym_block077_benchmark()
    gates = {
        "G1_cycle2_charter_ingested_and_77_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 76
            and rep.active_blocks_after_deploy == 77
            and rep.min_k_blocks_live == 1
            and rep.regions_covered == 15
            and rep.peer_borders_linked == 3
        ),
        "G2_coding_gym_pipeline_and_zero_corridor_severances": (
            rep.min_gym_stages_passed == 4
            and rep.total_corridor_severances == 0
            and rep.corridor_continuity_rate == 1.0
        ),
        "G3_biodiversity_continuity_and_reserve_floors": (
            rep.min_biodiversity_continuity >= 0.85
            and rep.min_region_reserve >= 0.25
        ),
        "G4_ecological_corridor_resilience_lift": (
            rep.mean_governed_eco_resilience >= 0.90
            and rep.mean_eco_lift >= 0.65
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
    print(f"Suite 322 / Brick 305 — Glion[CodingGym-v890-Block077-EcologicalCorridorRewildingMesh]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  gym_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(k_live={rep.min_k_blocks_live}/4) stages={rep.min_gym_stages_passed}/4 regions={rep.regions_covered} "
        f"borders={rep.peer_borders_linked} epochs/seed={rep.epochs_per_seed} severances={rep.total_corridor_severances} "
        f"min_bio={rep.min_biodiversity_continuity:.4f} min_res={rep.min_region_reserve:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  eco_and_defense: base={rep.mean_baseline_eco_resilience:.4f} -> governed={rep.mean_governed_eco_resilience:.4f} "
        f"(+{rep.mean_eco_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v890_coding_gym_block077_b305())
