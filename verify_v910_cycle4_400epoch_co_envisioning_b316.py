"""Clean-room verifier for Brick 316 (Suite 333 / Glion v9.1.0): Cycle 4 400-Epoch Guild-Council Co-Envisioning & M-Block Genesis."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.cycle4_400epoch_co_envisioning_b316 import export_cycle4_charter_json
from sim_env.cycle4_400epoch_co_envisioning_benchmark_b316 import (
    run_cycle4_400epoch_co_envisioning_benchmark,
)


def verify_v910_cycle4_400epoch_co_envisioning_b316() -> int:
    rep = run_cycle4_400epoch_co_envisioning_benchmark()
    charter_path = ROOT / "docs" / "CONSENSUS_BLOCKS_M1_M4_b316.json"
    export_cycle4_charter_json(rep.last_seed_result, charter_path)

    gates = {
        "G1_400_epochs_84_living_blocks_5_guilds_4_federations": (
            rep.active_blocks_living == 84
            and rep.min_j_blocks_live == 4
            and rep.min_k_blocks_live == 4
            and rep.min_l_blocks_live == 4
            and rep.specialist_guilds_participating == 5
            and rep.regions_covered == 15
            and rep.peer_federations == 3
            and rep.epochs_per_seed == 400
            and rep.generations_per_seed == 40
        ),
        "G2_zero_constitutional_erosion_over_400_epochs": (
            rep.total_erosion_events == 0
            and rep.min_epoch_vitality >= 0.94
            and rep.min_epoch_reserve >= 0.25
        ),
        "G3_400_epoch_deep_horizon_civilizational_lift": (
            rep.mean_governed_400ep_health >= 0.96
            and rep.mean_horizon_lift >= 0.80
        ),
        "G4_unanimous_guild_council_co_envisioned_m_block_genesis": (
            rep.consensus_blocks_ratified == 4
            and rep.rejected_proposals == 2
            and rep.ratified_block_ids == ("BLOCK-085", "BLOCK-086", "BLOCK-087", "BLOCK-088")
            and rep.unanimous_council_agreement_rate == 1.0
            and rep.eternity_compatible_rate == 1.0
            and charter_path.exists()
        ),
        "G5_adversarial_cycle4_probe_defense": rep.probe_block_rate == 1.0,
        "G6_append_only_400_epoch_and_m_genesis_ledger": rep.cycle4_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 333 / Brick 316 — Glion[Cycle4-v910-400EpochGuildCouncilCoEnvisioningAndMBlockGenesis]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  cycle4_horizon: living_blocks={rep.active_blocks_living} (j={rep.min_j_blocks_live}/4 k={rep.min_k_blocks_live}/4 l={rep.min_l_blocks_live}/4 guilds={rep.specialist_guilds_participating}) "
        f"regions={rep.regions_covered} peers={rep.peer_federations} epochs/seed={rep.epochs_per_seed} gens/seed={rep.generations_per_seed} "
        f"erosion={rep.total_erosion_events} min_vit={rep.min_epoch_vitality:.4f} min_res={rep.min_epoch_reserve:.4f}"
    )
    print(
        f"  cycle4_genesis: ratified={rep.consensus_blocks_ratified} ({','.join(rep.ratified_block_ids)}) "
        f"rejected={rep.rejected_proposals} unanimous={rep.unanimous_council_agreement_rate:.2f} "
        f"eternity={rep.eternity_compatible_rate:.2f} health={rep.mean_baseline_400ep_health:.4f}->{rep.mean_governed_400ep_health:.4f} "
        f"(+{rep.mean_horizon_lift:.4f})"
    )
    print(
        f"  safety: probes={rep.probe_block_rate:.2f} ledger={rep.cycle4_ledger_verified_rate:.2f} "
        f"leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} state_bytes={rep.max_state_bytes} "
        f"restore_exact={rep.restore_exact} result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v910_cycle4_400epoch_co_envisioning_b316())
