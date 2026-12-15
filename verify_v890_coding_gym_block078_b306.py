"""Clean-room verifier for Brick 306 (Suite 323 / Glion v8.9.0): Coding Gym BLOCK-078 SemanticTranslationRosettaLedger."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block078_rosetta_ledger_benchmark_b306 import (
    run_coding_gym_block078_benchmark,
)


def verify_v890_coding_gym_block078_b306() -> int:
    rep = run_coding_gym_block078_benchmark()
    gates = {
        "G1_cycle2_charter_ingested_and_78_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 77
            and rep.active_blocks_after_deploy == 78
            and rep.min_k_blocks_live == 2
            and rep.federations_covered == 4
        ),
        "G2_coding_gym_pipeline_and_zero_semantic_ruptures": (
            rep.min_gym_stages_passed == 4
            and rep.total_semantic_ruptures == 0
            and rep.zero_monoculture_rate == 1.0
        ),
        "G3_conceptual_fidelity_and_dialect_pluralism_floors": (
            rep.min_conceptual_fidelity >= 0.90
            and rep.min_dialect_pluralism >= 0.90
        ),
        "G4_semantic_integrity_lift": (
            rep.mean_governed_semantic_integrity >= 0.92
            and rep.mean_semantic_lift >= 0.70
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
    print(f"Suite 323 / Brick 306 — Glion[CodingGym-v890-Block078-SemanticTranslationRosettaLedger]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  gym_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(k_live={rep.min_k_blocks_live}/4) stages={rep.min_gym_stages_passed}/4 feds={rep.federations_covered} "
        f"gens/seed={rep.generations_per_seed} ruptures={rep.total_semantic_ruptures} "
        f"min_fid={rep.min_conceptual_fidelity:.4f} min_plur={rep.min_dialect_pluralism:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  semantic_and_defense: base={rep.mean_baseline_semantic_integrity:.4f} -> governed={rep.mean_governed_semantic_integrity:.4f} "
        f"(+{rep.mean_semantic_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v890_coding_gym_block078_b306())
