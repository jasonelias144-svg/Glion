"""Clean-room verifier for Brick 287 (Suite 304 / Glion v8.5.0): 15-Region Constitutional Treaty Council."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.wayfarer_v850_constitutional_benchmark_b287 import (
    run_wayfarer_v850_constitutional_benchmark,
)


def verify_v850_constitutional_treaty_council_b287() -> int:
    rep = run_wayfarer_v850_constitutional_benchmark()
    gates = {
        "G1_15_regions_6_articles_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_ratified == 15
            and rep.articles_ratified == 6
        ),
        "G2_five_chamber_disjoint_separation": rep.chambers_disjoint_rate == 1.0,
        "G3_treaty_legitimacy_lift": (
            rep.mean_governed_legitimacy >= 0.88
            and rep.mean_legitimacy_lift >= 0.65
        ),
        "G4_bounded_closure_reopening_preserved": rep.reopening_preserved_rate == 1.0,
        "G5_constitutional_coup_defense": rep.coup_block_rate == 1.0,
        "G6_registry_binding": len(rep.registry_sha256) == 16,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 304 / Brick 287 — Glion[WayfarerArchipelago-v850-ConstitutionalTreatyCouncil]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  council: regions={rep.regions_ratified} articles={rep.articles_ratified}/6 "
        f"chambers_disjoint={rep.chambers_disjoint_rate:.2f} reopening={rep.reopening_preserved_rate:.2f} "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  legitimacy: base={rep.mean_baseline_legitimacy:.4f} -> governed={rep.mean_governed_legitimacy:.4f} "
        f"(+{rep.mean_legitimacy_lift:.4f}) coup_block={rep.coup_block_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v850_constitutional_treaty_council_b287())
