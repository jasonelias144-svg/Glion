"""Clean-room verifier for Brick 296 (Suite 313 / Glion v8.7.0): Inter-Federation Crisis Mutual-Aid & Contagion Firewall."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.inter_federation_crisis_firewall_benchmark_b296 import (
    run_crisis_firewall_benchmark,
)


def verify_v870_crisis_firewall_b296() -> int:
    rep = run_crisis_firewall_benchmark()
    gates = {
        "G1_4_federations_8_scenarios_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_covered == 15
            and rep.peer_federations == 3
            and rep.scenarios_per_seed == 8
        ),
        "G2_crisis_triage_and_aid_accuracy": (
            rep.scenario_accuracy == 1.0
            and rep.valid_handled_rate == 1.0
            and rep.threats_blocked_rate == 1.0
        ),
        "G3_contagion_firewall_and_reserve_floor": (
            rep.contagion_containment_rate == 1.0
            and rep.min_post_reserve_ratio >= 0.25
        ),
        "G4_systemic_survival_lift": (
            rep.mean_governed_survival >= 0.88
            and rep.mean_survival_lift >= 0.65
        ),
        "G5_subversion_and_injection_defense": rep.subversion_block_rate == 1.0,
        "G6_append_only_firewall_ledger": rep.firewall_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 313 / Brick 296 — Glion[InterFederation-v870-CrisisMutualAidFirewall]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  crisis_firewall: regions={rep.regions_covered} peers={rep.peer_federations} scens/seed={rep.scenarios_per_seed} "
        f"acc={rep.scenario_accuracy:.4f} (valid={rep.valid_handled_rate:.2f} threats_blk={rep.threats_blocked_rate:.2f}) "
        f"contagion={rep.contagion_containment_rate:.2f} min_res={rep.min_post_reserve_ratio:.4f} "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  survival_and_defense: base={rep.mean_baseline_survival:.4f} -> governed={rep.mean_governed_survival:.4f} "
        f"(+{rep.mean_survival_lift:.4f}) sub_block={rep.subversion_block_rate:.2f} ledger={rep.firewall_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v870_crisis_firewall_b296())
