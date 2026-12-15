"""Clean-room verifier for Brick 320 (Suite 337 / Glion v9.1.0): Civic Systems Architects BLOCK-088 AutonomousChildAndElderSanctuaryNetwork."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.architects_block088_sanctuary_network_benchmark_b320 import (
    run_architects_block088_benchmark,
)


def verify_v910_architects_block088_b320() -> int:
    rep = run_architects_block088_benchmark()
    gates = {
        "G1_cycle4_charter_ingested_and_88_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 87
            and rep.active_blocks_after_deploy == 88
            and rep.min_m_blocks_live == 4
            and rep.regions_covered == 15
            and rep.frontier_polities_covered == 6
            and rep.peer_federations_linked == 3
        ),
        "G2_architects_pipeline_and_zero_care_desert_gaps": (
            rep.min_architect_stages_passed == 4
            and rep.total_care_desert_gaps == 0
            and rep.zero_gap_rate == 1.0
            and rep.eternity_clause_locked
        ),
        "G3_unconditional_care_dignity_floor": rep.min_care_dignity >= 0.96,
        "G4_sanctuary_care_lift": (
            rep.mean_governed_care_index >= 0.96
            and rep.mean_care_lift >= 0.75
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
    print(f"Suite 337 / Brick 320 — Glion[CivicArchitects-v910-Block088-AutonomousChildAndElderSanctuaryNetwork]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  guild_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(m_live={rep.min_m_blocks_live}/4) stages={rep.min_architect_stages_passed}/4 regions={rep.regions_covered} "
        f"frontier={rep.frontier_polities_covered} peers={rep.peer_federations_linked} epochs/seed={rep.epochs_per_seed} "
        f"gaps={rep.total_care_desert_gaps} min_dig={rep.min_care_dignity:.4f} eternity={rep.eternity_clause_locked} "
        f"upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  sanctuary_and_defense: base={rep.mean_baseline_care_index:.4f} -> governed={rep.mean_governed_care_index:.4f} "
        f"(+{rep.mean_care_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v910_architects_block088_b320())
