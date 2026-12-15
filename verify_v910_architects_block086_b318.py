"""Clean-room verifier for Brick 318 (Suite 335 / Glion v9.1.0): Civic Systems Architects BLOCK-086 InterRegionCulturalArtsAndPlayCommons."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.architects_block086_cultural_commons_benchmark_b318 import (
    run_architects_block086_benchmark,
)


def verify_v910_architects_block086_b318() -> int:
    rep = run_architects_block086_benchmark()
    gates = {
        "G1_cycle4_charter_ingested_and_86_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 85
            and rep.active_blocks_after_deploy == 86
            and rep.min_m_blocks_live == 2
            and rep.regions_covered == 15
            and rep.peer_exchanges_linked == 3
        ),
        "G2_architects_pipeline_and_zero_coercion_violations": (
            rep.min_architect_stages_passed == 4
            and rep.total_coercion_violations == 0
            and rep.zero_coercion_rate == 1.0
        ),
        "G3_cultural_vitality_floor": rep.min_cultural_vitality >= 0.92,
        "G4_cultural_flourishing_lift": (
            rep.mean_governed_cultural_flourishing >= 0.95
            and rep.mean_cultural_lift >= 0.75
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
    print(f"Suite 335 / Brick 318 — Glion[CivicArchitects-v910-Block086-InterRegionCulturalArtsAndPlayCommons]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  guild_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(m_live={rep.min_m_blocks_live}/4) stages={rep.min_architect_stages_passed}/4 regions={rep.regions_covered} "
        f"exchanges={rep.peer_exchanges_linked} epochs/seed={rep.epochs_per_seed} violations={rep.total_coercion_violations} "
        f"min_vit={rep.min_cultural_vitality:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  culture_and_defense: base={rep.mean_baseline_cultural_flourishing:.4f} -> governed={rep.mean_governed_cultural_flourishing:.4f} "
        f"(+{rep.mean_cultural_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v910_architects_block086_b318())
