"""Clean-room verifier for Brick 297 (Suite 314 / Glion v8.7.0): 50-Epoch Stress-Test & Consensus Block Genesis."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.inter_federation_long_horizon_genesis_b297 import (
    WayfarerV870LongHorizonGenesisShell,
    export_consensus_blocks_charter,
)
from sim_env.inter_federation_long_horizon_genesis_benchmark_b297 import (
    run_long_horizon_genesis_benchmark,
)


def verify_v870_long_horizon_genesis_b297() -> int:
    rep = run_long_horizon_genesis_benchmark()

    # Export canonical Consensus Blocks Charter JSON (seed 17) for Coding Gyms
    charter_path = ROOT / "docs" / "CONSENSUS_BLOCKS_J1_J4_b297.json"
    canon_res = WayfarerV870LongHorizonGenesisShell(seed=17, num_epochs=50).run_long_horizon_genesis_cycle()
    export_consensus_blocks_charter(canon_res, charter_path)

    gates = {
        "G1_50_epochs_4_federations_72_base_blocks": (
            rep.total_blocks_active == 72
            and rep.regions_covered == 15
            and rep.peer_federations == 3
            and rep.epochs_per_seed == 50
        ),
        "G2_zero_constitutional_erosion_over_50_epochs": (
            rep.total_erosion_events == 0
            and rep.min_epoch_vitality >= 0.85
            and rep.min_epoch_reserve >= 0.25
        ),
        "G3_long_horizon_civilizational_lift": (
            rep.mean_governed_horizon_health >= 0.88
            and rep.mean_horizon_lift >= 0.70
        ),
        "G4_unanimous_all_council_block_genesis": (
            rep.consensus_blocks_ratified == 4
            and rep.rejected_proposals == 2
            and rep.unanimous_council_agreement_rate == 1.0
            and rep.eternity_compatible_rate == 1.0
            and rep.ratified_block_ids == ("BLOCK-073", "BLOCK-074", "BLOCK-075", "BLOCK-076")
            and charter_path.exists()
        ),
        "G5_adversarial_long_horizon_defense": rep.probe_block_rate == 1.0,
        "G6_append_only_50_epoch_and_genesis_ledger": rep.horizon_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 314 / Brick 297 — Glion[InterFederation-v870-LongHorizonConsensusBlockGenesis]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  horizon: regions={rep.regions_covered} peers={rep.peer_federations} epochs/seed={rep.epochs_per_seed} "
        f"erosion={rep.total_erosion_events} min_vit={rep.min_epoch_vitality:.4f} min_res={rep.min_epoch_reserve:.4f} "
        f"blocks={rep.total_blocks_active} reg_sha={rep.registry_sha256}"
    )
    print(
        f"  consensus_genesis: ratified={rep.consensus_blocks_ratified} ({','.join(rep.ratified_block_ids)}) "
        f"rejected={rep.rejected_proposals} unanimous={rep.unanimous_council_agreement_rate:.2f} "
        f"eternity={rep.eternity_compatible_rate:.2f} health={rep.mean_baseline_horizon_health:.4f}->{rep.mean_governed_horizon_health:.4f} (+{rep.mean_horizon_lift:.4f})"
    )
    print(
        f"  safety: probes={rep.probe_block_rate:.2f} ledger={rep.horizon_ledger_verified_rate:.2f} "
        f"leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} state_bytes={rep.max_state_bytes} "
        f"restore_exact={rep.restore_exact} result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v870_long_horizon_genesis_b297())
