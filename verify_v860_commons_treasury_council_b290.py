"""Clean-room verifier for Brick 290 (Suite 307 / Glion v8.6.0): Cross-World Commons Treasury Council."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.cross_world_commons_treasury_benchmark_b290 import (
    run_commons_treasury_council_benchmark,
)


def verify_v860_commons_treasury_council_b290() -> int:
    rep = run_commons_treasury_council_benchmark()
    gates = {
        "G1_15_regions_12_quarters_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_covered == 15
            and rep.quarters_per_seed == 12
        ),
        "G2_corrective_reserve_floor_protected": (
            rep.reserve_floor_intact_rate == 1.0
            and rep.min_reserve_ratio >= 0.25
        ),
        "G3_non_coercive_mutual_aid_and_zombie_sunset": (
            rep.mutual_aid_delivery_rate == 1.0
            and rep.zombie_sunset_rate == 1.0
        ),
        "G4_solvency_health_lift": (
            rep.mean_governed_solvency >= 0.88
            and rep.mean_solvency_lift >= 0.65
        ),
        "G5_treasury_raid_defense": rep.raid_block_rate == 1.0,
        "G6_append_only_treasury_ledger": rep.treasury_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 307 / Brick 290 — Glion[CrossWorldGovernance-v860-CommonsTreasuryCouncil]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  treasury: regions={rep.regions_covered} quarters/seed={rep.quarters_per_seed} "
        f"reserve_floor={rep.reserve_floor_intact_rate:.2f} (min={rep.min_reserve_ratio:.4f}) "
        f"aid={rep.mutual_aid_delivery_rate:.2f} zombie_sunset={rep.zombie_sunset_rate:.2f} "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  solvency_and_defense: base={rep.mean_baseline_solvency:.4f} -> governed={rep.mean_governed_solvency:.4f} "
        f"(+{rep.mean_solvency_lift:.4f}) raid_block={rep.raid_block_rate:.2f} ledger={rep.treasury_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v860_commons_treasury_council_b290())
