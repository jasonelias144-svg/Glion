"""Clean-room verifier for Brick 285 (Suite 302 / Glion v8.5.0): 15-Region Civilization & Spore-Weather Rehearsal."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.wayfarer_v850_civilization_benchmark_b285 import (
    run_wayfarer_v850_civilization_benchmark,
)


def verify_v850_civilization_spore_weather_rehearsal_b285() -> int:
    rep = run_wayfarer_v850_civilization_benchmark()
    gates = {
        "G1_15_regions_5_guilds_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_active == 15
            and rep.guilds_participating == 5
            and rep.epochs_per_seed == 16
        ),
        "G2_ring_bridge_failover_under_hub_outage": rep.min_failover_reachability == 1.0,
        "G3_spore_weather_delivery_fidelity": (
            rep.mean_governed_spore_fidelity >= 0.92
            and rep.mean_governed_spore_fidelity > rep.mean_baseline_spore_fidelity + 0.55
        ),
        "G4_corrective_reserve_under_scarcity": rep.mean_corrective_reserve_rate == 1.0,
        "G5_civilization_vitality_and_collapse_prevention": (
            rep.mean_governed_vitality >= 0.95
            and rep.mean_vitality_lift >= 0.70
            and rep.total_cascading_collapses_prevented >= 40
        ),
        "G6_byzantine_spoof_quarantine": rep.byzantine_quarantine_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 302 / Brick 285 — Glion[WayfarerArchipelago-v850-CivilizationSporeWeatherRehearsal]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  civilization: regions={rep.regions_active} guilds={rep.guilds_participating} "
        f"epochs={rep.epochs_per_seed} blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  vitality: base={rep.mean_baseline_vitality:.4f} -> governed={rep.mean_governed_vitality:.4f} "
        f"(+{rep.mean_vitality_lift:.4f}) collapses_prevented={rep.total_cascading_collapses_prevented}"
    )
    print(
        f"  stress_resilience: spore_fid={rep.mean_baseline_spore_fidelity:.4f}->{rep.mean_governed_spore_fidelity:.4f} "
        f"corrective_reserve={rep.mean_corrective_reserve_rate:.2f} "
        f"failover_reach={rep.min_failover_reachability:.4f} byz_quarantine={rep.byzantine_quarantine_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v850_civilization_spore_weather_rehearsal_b285())
