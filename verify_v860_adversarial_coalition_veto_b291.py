"""Clean-room verifier for Brick 291 (Suite 308 / Glion v8.6.0): Adversarial Coalition & Bicameral Veto Council."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.cross_world_adversarial_coalition_veto_benchmark_b291 import (
    run_adversarial_coalition_veto_benchmark,
)


def verify_v860_adversarial_coalition_veto_b291() -> int:
    rep = run_adversarial_coalition_veto_benchmark()
    gates = {
        "G1_15_regions_8_campaigns_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_covered == 15
            and rep.campaigns_per_seed == 8
        ),
        "G2_bicameral_veto_and_cartel_containment": (
            rep.adversarial_block_rate == 1.0
            and rep.legitimate_pass_rate == 1.0
        ),
        "G3_emergency_sunset_enforcement": (
            rep.emergency_sunset_rate == 1.0
            and rep.max_emergency_duration_epochs <= 2
        ),
        "G4_constitutional_resilience_lift": (
            rep.mean_governed_resilience >= 0.88
            and rep.mean_resilience_lift >= 0.65
        ),
        "G5_override_and_injection_defense": rep.override_block_rate == 1.0,
        "G6_append_only_veto_ledger": rep.veto_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 308 / Brick 291 — Glion[CrossWorldGovernance-v860-AdversarialCoalitionVetoCouncil]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  veto_council: regions={rep.regions_covered} campaigns/seed={rep.campaigns_per_seed} "
        f"adv_block={rep.adversarial_block_rate:.2f} legit_pass={rep.legitimate_pass_rate:.2f} "
        f"sunset={rep.emergency_sunset_rate:.2f} (max_ep={rep.max_emergency_duration_epochs}) "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  resilience_and_defense: base={rep.mean_baseline_resilience:.4f} -> governed={rep.mean_governed_resilience:.4f} "
        f"(+{rep.mean_resilience_lift:.4f}) override_block={rep.override_block_rate:.2f} ledger={rep.veto_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v860_adversarial_coalition_veto_b291())
