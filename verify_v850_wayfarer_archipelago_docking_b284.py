"""Clean-room verifier for Brick 284 (Suite 301 / Glion v8.5.0): Wayfarer 15-Region Archipelago Docking."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.wayfarer_v850_archipelago_benchmark_b284 import (
    run_wayfarer_v850_archipelago_benchmark,
)


def verify_v850_wayfarer_archipelago_docking_b284() -> int:
    rep = run_wayfarer_v850_archipelago_benchmark()
    gates = {
        "G1_72_blocks_and_15_region_archipelago": (
            rep.total_blocks_active == 72
            and rep.baseline_regions == 11
            and rep.docked_new_worlds == 4
            and rep.total_regions_after_dock == 15
        ),
        "G2_all_pairs_reachability_and_roundtrip": (
            rep.all_pairs_reachability == 1.0
            and rep.roundtrip_home_rate == 1.0
        ),
        "G3_portal_transit_integrity": rep.mean_portal_transit_integrity >= 0.85,
        "G4_four_world_expedition_fitness_lift": (
            rep.mean_governed_expedition_fitness >= 0.92
            and rep.mean_expedition_fitness_lift >= 0.60
        ),
        "G5_inhabitant_survival_and_hazards_prevented": (
            rep.inhabitant_survival_rate == 1.0
            and rep.total_hazards_prevented >= 120
        ),
        "G6_adversarial_docking_defense": rep.adversarial_dock_block_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 301 / Brick 284 — Glion[WayfarerArchipelago-v850-MultiWorldDocking]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  archipelago: regions={rep.baseline_regions}+{rep.docked_new_worlds}={rep.total_regions_after_dock} "
        f"reach={rep.all_pairs_reachability:.4f} roundtrip={rep.roundtrip_home_rate:.4f} "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  expedition: base={rep.mean_baseline_expedition_fitness:.4f} -> "
        f"governed={rep.mean_governed_expedition_fitness:.4f} (+{rep.mean_expedition_fitness_lift:.4f}) "
        f"portal_int={rep.mean_portal_transit_integrity:.4f} survival={rep.inhabitant_survival_rate:.2f} "
        f"hazards_prevented={rep.total_hazards_prevented}"
    )
    print(
        f"  defense_and_safety: adv_dock_block={rep.adversarial_dock_block_rate:.2f} "
        f"leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v850_wayfarer_archipelago_docking_b284())
