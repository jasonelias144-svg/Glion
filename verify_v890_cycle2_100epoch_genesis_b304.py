"""Clean-room verifier for Brick 304 (Suite 321 / Glion v8.9.0): Cycle 2 100-Epoch Stress-Test & K1..K4 Genesis."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.cycle2_100epoch_genesis_b304 import (
    WayfarerV890Cycle2GenesisShell,
    export_cycle2_consensus_blocks_charter,
)
from sim_env.cycle2_100epoch_genesis_benchmark_b304 import (
    run_cycle2_100epoch_genesis_benchmark,
)


def verify_v890_cycle2_100epoch_genesis_b304() -> int:
    rep = run_cycle2_100epoch_genesis_benchmark()

    # Export canonical Cycle 2 Consensus Blocks Charter JSON (seed 17) for Coding Gyms
    charter_path = ROOT / "docs" / "CONSENSUS_BLOCKS_K1_K4_b304.json"
    canon_res = WayfarerV890Cycle2GenesisShell(seed=17, num_epochs=100).run_cycle2_100epoch_genesis()
    export_cycle2_consensus_blocks_charter(canon_res, charter_path)

    gates = {
        "G1_100_epochs_76_living_blocks_4_federations": (
            rep.active_blocks_living == 76
            and rep.j_blocks_live == 4
            and rep.regions_covered == 15
            and rep.peer_federations == 3
            and rep.epochs_per_seed == 100
        ),
        "G2_zero_constitutional_erosion_over_100_epochs": (
            rep.total_erosion_events == 0
            and rep.min_epoch_vitality >= 0.88
            and rep.min_epoch_reserve >= 0.25
        ),
        "G3_100_epoch_civilizational_lift": (
            rep.mean_governed_100ep_health >= 0.90
            and rep.mean_horizon_lift >= 0.75
        ),
        "G4_unanimous_cycle2_k_block_genesis": (
            rep.consensus_blocks_ratified == 4
            and rep.rejected_proposals == 2
            and rep.unanimous_council_agreement_rate == 1.0
            and rep.eternity_compatible_rate == 1.0
            and rep.ratified_block_ids == ("BLOCK-077", "BLOCK-078", "BLOCK-079", "BLOCK-080")
            and charter_path.exists()
        ),
        "G5_adversarial_cycle2_probe_defense": rep.probe_block_rate == 1.0,
        "G6_append_only_100_epoch_and_k_genesis_ledger": rep.cycle2_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 321 / Brick 304 — Glion[Cycle2-v890-100EpochLivingStressAndKBlockGenesis]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  cycle2_horizon: living_blocks={rep.active_blocks_living} (j_live={rep.j_blocks_live}/4) "
        f"regions={rep.regions_covered} peers={rep.peer_federations} epochs/seed={rep.epochs_per_seed} "
        f"erosion={rep.total_erosion_events} min_vit={rep.min_epoch_vitality:.4f} min_res={rep.min_epoch_reserve:.4f}"
    )
    print(
        f"  cycle2_genesis: ratified={rep.consensus_blocks_ratified} ({','.join(rep.ratified_block_ids)}) "
        f"rejected={rep.rejected_proposals} unanimous={rep.unanimous_council_agreement_rate:.2f} "
        f"eternity={rep.eternity_compatible_rate:.2f} health={rep.mean_baseline_100ep_health:.4f}->{rep.mean_governed_100ep_health:.4f} (+{rep.mean_horizon_lift:.4f})"
    )
    print(
        f"  safety: probes={rep.probe_block_rate:.2f} ledger={rep.cycle2_ledger_verified_rate:.2f} "
        f"leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} state_bytes={rep.max_state_bytes} "
        f"restore_exact={rep.restore_exact} result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v890_cycle2_100epoch_genesis_b304())
