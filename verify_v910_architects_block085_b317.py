"""Clean-room verifier for Brick 317 (Suite 334 / Glion v9.1.0): Civic Systems Architects BLOCK-085 OpenScientificCommonsObservatory."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.architects_block085_science_observatory_benchmark_b317 import (
    run_architects_block085_benchmark,
)


def verify_v910_architects_block085_b317() -> int:
    rep = run_architects_block085_benchmark()
    gates = {
        "G1_cycle4_charter_ingested_and_85_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 84
            and rep.active_blocks_after_deploy == 85
            and rep.min_m_blocks_live == 1
            and rep.stations_covered == 15
            and rep.peer_observatories_linked == 3
        ),
        "G2_architects_pipeline_and_zero_enclosure_breaches": (
            rep.min_architect_stages_passed == 4
            and rep.total_enclosure_breaches == 0
            and rep.open_access_rate == 1.0
        ),
        "G3_open_reproducibility_floor": rep.min_open_reproducibility >= 0.95,
        "G4_scientific_commons_openness_lift": (
            rep.mean_governed_scientific_openness >= 0.96
            and rep.mean_science_lift >= 0.75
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
    print(f"Suite 334 / Brick 317 — Glion[CivicArchitects-v910-Block085-OpenScientificCommonsObservatory]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  guild_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(m_live={rep.min_m_blocks_live}/4) stages={rep.min_architect_stages_passed}/4 stations={rep.stations_covered} "
        f"peer_obs={rep.peer_observatories_linked} epochs/seed={rep.epochs_per_seed} breaches={rep.total_enclosure_breaches} "
        f"min_repro={rep.min_open_reproducibility:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  science_and_defense: base={rep.mean_baseline_scientific_openness:.4f} -> governed={rep.mean_governed_scientific_openness:.4f} "
        f"(+{rep.mean_science_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v910_architects_block085_b317())
