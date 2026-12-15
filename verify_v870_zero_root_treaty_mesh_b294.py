"""Clean-room verifier for Brick 294 (Suite 311 / Glion v8.7.0): Zero-Root-Trust Inter-Federation Treaty Mesh."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.inter_federation_treaty_mesh_benchmark_b294 import (
    run_zero_root_treaty_mesh_benchmark,
)


def verify_v870_zero_root_treaty_mesh_b294() -> int:
    rep = run_zero_root_treaty_mesh_benchmark()
    gates = {
        "G1_4_federations_8_events_72_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_covered == 15
            and rep.peer_federations == 3
            and rep.events_per_seed == 8
        ),
        "G2_zero_root_handshake_and_event_accuracy": (
            rep.event_accuracy == 1.0
            and rep.valid_succeeded_rate == 1.0
            and rep.invalid_rejected_rate == 1.0
        ),
        "G3_zero_root_and_non_escalatory_mediation": (
            rep.zero_root_integrity_rate == 1.0
            and rep.non_escalatory_mediation_rate == 1.0
        ),
        "G4_diplomatic_stability_lift": (
            rep.mean_governed_stability >= 0.88
            and rep.mean_stability_lift >= 0.65
        ),
        "G5_diplomatic_attack_and_injection_defense": rep.attack_block_rate == 1.0,
        "G6_append_only_treaty_mesh_ledger": rep.mesh_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 311 / Brick 294 — Glion[InterFederation-v870-ZeroRootTrustTreatyMesh]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  treaty_mesh: regions={rep.regions_covered} peers={rep.peer_federations} events/seed={rep.events_per_seed} "
        f"acc={rep.event_accuracy:.4f} (valid={rep.valid_succeeded_rate:.2f} invalid_rej={rep.invalid_rejected_rate:.2f}) "
        f"zero_root={rep.zero_root_integrity_rate:.2f} mediation={rep.non_escalatory_mediation_rate:.2f} "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  stability_and_defense: base={rep.mean_baseline_stability:.4f} -> governed={rep.mean_governed_stability:.4f} "
        f"(+{rep.mean_stability_lift:.4f}) attack_block={rep.attack_block_rate:.2f} ledger={rep.mesh_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v870_zero_root_treaty_mesh_b294())
