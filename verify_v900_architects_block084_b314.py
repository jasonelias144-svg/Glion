"""Clean-room verifier for Brick 314 (Suite 331 / Glion v9.0.0): Civic Systems Architects BLOCK-084 GenerationalLivingConsentAudit."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block084_living_consent_benchmark_b314 import (
    run_architects_block084_benchmark,
)


def verify_v900_architects_block084_b314() -> int:
    rep = run_architects_block084_benchmark()
    gates = {
        "G1_cycle3_charter_ingested_and_84_blocks_active": (
            rep.charter_verified_rate == 1.0
            and rep.base_blocks == 83
            and rep.active_blocks_after_deploy == 84
            and rep.min_j_blocks_live == 4
            and rep.min_k_blocks_live == 4
            and rep.min_l_blocks_live == 4
            and rep.specialist_guilds_active == 5
            and rep.councils_covered == 6
            and rep.regions_covered == 15
        ),
        "G2_architects_pipeline_and_zero_dead_hand_dogma": (
            rep.min_architect_stages_passed == 4
            and rep.total_dogma_failures == 0
            and rep.min_generational_renewals == 8
            and rep.eternity_safeguard_rate == 1.0
        ),
        "G3_living_consent_vitality_floor": rep.min_living_consent >= 0.94,
        "G4_generational_living_consent_lift": (
            rep.mean_governed_living_consent >= 0.95
            and rep.mean_consent_lift >= 0.75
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
    print(f"Suite 331 / Brick 314 — Glion[CivicArchitects-v900-Block084-GenerationalLivingConsentAudit]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  guild_deploy: charter={rep.charter_verified_rate:.2f} blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} "
        f"(j={rep.min_j_blocks_live}/4 k={rep.min_k_blocks_live}/4 l={rep.min_l_blocks_live}/4 guilds={rep.specialist_guilds_active}) "
        f"stages={rep.min_architect_stages_passed}/4 councils={rep.councils_covered} regions={rep.regions_covered} "
        f"epochs/seed={rep.epochs_per_seed} renewals={rep.min_generational_renewals} failures={rep.total_dogma_failures} "
        f"min_cons={rep.min_living_consent:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  consent_and_defense: base={rep.mean_baseline_living_consent:.4f} -> governed={rep.mean_governed_living_consent:.4f} "
        f"(+{rep.mean_consent_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v900_architects_block084_b314())
