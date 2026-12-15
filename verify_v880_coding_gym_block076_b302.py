"""Clean-room verifier for Brick 302 (Suite 319 / Glion v8.8.0): Coding Gym BLOCK-076 IntergenerationalCraftGuilds."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block076_craft_guilds_benchmark_b302 import (
    run_coding_gym_block076_benchmark,
)


def verify_v880_coding_gym_block076_b302() -> int:
    rep = run_coding_gym_block076_benchmark()
    gates = {
        "G1_charter_ingested_and_76_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 72
            and rep.active_blocks_after_deploy == 76
            and rep.j_blocks_live == 4
            and rep.regions_covered == 15
        ),
        "G2_coding_gym_pipeline_and_zero_bottlenecks": (
            rep.min_gym_stages_passed == 4
            and rep.total_bottlenecks == 0
            and rep.voluntary_mobility_rate == 1.0
        ),
        "G3_decaying_scaffold_autonomy_verified": (
            rep.mean_scaffold_reduction >= 0.60
            and rep.mean_gen6_scaffold <= 0.20
        ),
        "G4_craft_mastery_lift": (
            rep.mean_governed_craft_mastery >= 0.90
            and rep.mean_craft_lift >= 0.65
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
    print(f"Suite 319 / Brick 302 — Glion[CodingGym-v880-Block076-IntergenerationalCraftGuilds]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  gym_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(j_live={rep.j_blocks_live}/4) stages={rep.min_gym_stages_passed}/4 regions={rep.regions_covered} "
        f"bottlenecks={rep.total_bottlenecks} scaffold={rep.mean_gen1_scaffold:.2f}->{rep.mean_gen6_scaffold:.2f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  craft_and_defense: base={rep.mean_baseline_craft_mastery:.4f} -> governed={rep.mean_governed_craft_mastery:.4f} "
        f"(+{rep.mean_craft_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v880_coding_gym_block076_b302())
