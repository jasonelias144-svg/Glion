"""Clean-room verifier for Brick 312 (Suite 329 / Glion v9.0.0): Specialist Guilds Charter & BLOCK-082 PlanetaryTippingPointEarlyBuffer."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block082_tipping_buffer_b312 import (
    export_specialist_guilds_charter,
)
from sim_env.coding_gym_block082_tipping_buffer_benchmark_b312 import (
    run_architects_block082_benchmark,
)


def verify_v900_architects_block082_b312() -> int:
    rep = run_architects_block082_benchmark()
    guilds_charter_path = ROOT / "docs" / "SPECIALIST_GUILDS_CHARTER_b312.json"
    export_specialist_guilds_charter(guilds_charter_path)

    gates = {
        "G1_five_specialist_guilds_chartered_and_82_blocks_active": (
            rep.specialist_guilds_chartered == 5
            and rep.unilateral_guild_authority_zero
            and guilds_charter_path.exists()
            and rep.charter_verified_rate == 1.0
            and rep.base_blocks == 81
            and rep.active_blocks_after_deploy == 82
            and rep.min_l_blocks_live == 2
            and rep.biomes_covered == 15
            and rep.peer_corridors_linked == 3
        ),
        "G2_architects_pipeline_and_zero_tipping_breaches": (
            rep.min_architect_stages_passed == 4
            and rep.total_tipping_breaches == 0
        ),
        "G3_early_lead_stability_and_reserve_floors": (
            rep.min_lead_epochs >= 4
            and rep.min_tipping_stability >= 0.90
            and rep.min_region_reserve >= 0.25
        ),
        "G4_planetary_tipping_buffer_lift": (
            rep.mean_governed_climate_stability >= 0.94
            and rep.mean_climate_lift >= 0.75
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
    print(f"Suite 329 / Brick 312 — Glion[CivicArchitects-v900-Block082-PlanetaryTippingPointEarlyBuffer]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  guilds_and_deploy: guilds={rep.specialist_guilds_chartered} (unilateral=0) charter={rep.charter_verified_rate:.2f} "
        f"blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} (l_live={rep.min_l_blocks_live}/4) "
        f"stages={rep.min_architect_stages_passed}/4 biomes={rep.biomes_covered} corridors={rep.peer_corridors_linked} "
        f"epochs/seed={rep.epochs_per_seed} breaches={rep.total_tipping_breaches} min_lead={rep.min_lead_epochs} "
        f"min_stab={rep.min_tipping_stability:.4f} min_res={rep.min_region_reserve:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  climate_and_defense: base={rep.mean_baseline_climate_stability:.4f} -> governed={rep.mean_governed_climate_stability:.4f} "
        f"(+{rep.mean_climate_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v900_architects_block082_b312())
