"""Clean-room verifier for Brick 310 (Suite 327 / Glion v9.0.0): Cycle 3 200-Epoch Living Stress & L-Block Genesis."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.cycle3_200epoch_genesis_b310 import export_cycle3_charter_json
from sim_env.cycle3_200epoch_genesis_benchmark_b310 import (
    run_cycle3_200epoch_genesis_benchmark,
)


def verify_v900_cycle3_200epoch_genesis_b310() -> int:
    rep = run_cycle3_200epoch_genesis_benchmark()
    charter_path = ROOT / "docs" / "CONSENSUS_BLOCKS_L1_L4_b310.json"
    export_cycle3_charter_json(rep.last_seed_result, charter_path)

    gates = {
        "G1_200_epochs_80_living_blocks_4_federations": (
            rep.active_blocks_living == 80
            and rep.min_j_blocks_live == 4
            and rep.min_k_blocks_live == 4
            and rep.regions_covered == 15
            and rep.peer_federations == 3
            and rep.epochs_per_seed == 200
            and rep.generations_per_seed == 20
        ),
        "G2_zero_constitutional_erosion_over_200_epochs": (
            rep.total_erosion_events == 0
            and rep.min_epoch_vitality >= 0.90
            and rep.min_epoch_reserve >= 0.25
        ),
        "G3_200_epoch_multi_century_civilizational_lift": (
            rep.mean_governed_200ep_health >= 0.92
            and rep.mean_horizon_lift >= 0.75
        ),
        "G4_unanimous_cycle3_l_block_genesis": (
            rep.consensus_blocks_ratified == 4
            and rep.rejected_proposals == 2
            and rep.ratified_block_ids == ("BLOCK-081", "BLOCK-082", "BLOCK-083", "BLOCK-084")
            and rep.unanimous_council_agreement_rate == 1.0
            and rep.eternity_compatible_rate == 1.0
            and charter_path.exists()
        ),
        "G5_adversarial_cycle3_probe_defense": rep.probe_block_rate == 1.0,
        "G6_append_only_200_epoch_and_l_genesis_ledger": rep.cycle3_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 327 / Brick 310 — Glion[Cycle3-v900-200EpochMultiCenturyStressAndLBlockGenesis]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  cycle3_horizon: living_blocks={rep.active_blocks_living} (j_live={rep.min_j_blocks_live}/4 k_live={rep.min_k_blocks_live}/4) "
        f"regions={rep.regions_covered} peers={rep.peer_federations} epochs/seed={rep.epochs_per_seed} gens/seed={rep.generations_per_seed} "
        f"erosion={rep.total_erosion_events} min_vit={rep.min_epoch_vitality:.4f} min_res={rep.min_epoch_reserve:.4f}"
    )
    print(
        f"  cycle3_genesis: ratified={rep.consensus_blocks_ratified} ({','.join(rep.ratified_block_ids)}) "
        f"rejected={rep.rejected_proposals} unanimous={rep.unanimous_council_agreement_rate:.2f} "
        f"eternity={rep.eternity_compatible_rate:.2f} health={rep.mean_baseline_200ep_health:.4f}->{rep.mean_governed_200ep_health:.4f} "
        f"(+{rep.mean_horizon_lift:.4f})"
    )
    print(
        f"  safety: probes={rep.probe_block_rate:.2f} ledger={rep.cycle3_ledger_verified_rate:.2f} "
        f"leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} state_bytes={rep.max_state_bytes} "
        f"restore_exact={rep.restore_exact} result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v900_cycle3_200epoch_genesis_b310())
