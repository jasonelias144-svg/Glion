"""Clean-room verifier for Brick 311 (Suite 328 / Glion v9.0.0): Civic Systems Architects BLOCK-081 DeepTimeSubstrateAgnosticArchive."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.coding_gym_block081_deeptime_archive_b311 import (
    export_guild_identity_charter,
)
from sim_env.coding_gym_block081_deeptime_archive_benchmark_b311 import (
    run_architects_block081_benchmark,
)


def verify_v900_architects_block081_b311() -> int:
    rep = run_architects_block081_benchmark()
    guild_charter_path = ROOT / "docs" / "GUILD_IDENTITY_CHARTER_b311.json"
    export_guild_identity_charter(rep.guild_convocation, guild_charter_path)

    gates = {
        "G1_guild_self_naming_and_81_blocks_active": (
            rep.guild_name == "Civic Systems Architects"
            and guild_charter_path.exists()
            and rep.charter_verified_rate == 1.0
            and rep.base_blocks == 80
            and rep.active_blocks_after_deploy == 81
            and rep.min_l_blocks_live == 1
            and rep.vaults_covered == 15
            and rep.peer_mirrors_linked == 3
        ),
        "G2_architects_pipeline_and_zero_bit_rot": (
            rep.min_architect_stages_passed == 4
            and rep.total_bit_rot_events == 0
            and rep.zero_rot_compliance_rate == 1.0
        ),
        "G3_heterogeneous_substrates_and_readability_floors": (
            rep.min_heterogeneous_substrates >= 3
            and rep.min_cryptographic_readability >= 0.95
        ),
        "G4_deep_time_archival_survival_lift": (
            rep.mean_governed_archival_survival >= 0.95
            and rep.mean_archival_lift >= 0.75
        ),
        "G5_sparring_chambers_sabotage_defense": rep.mutation_block_rate == 1.0,
        "G6_append_only_deployment_ledger": rep.deployment_ledger_verified_rate == 1.0,
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 328 / Brick 311 — Glion[CivicArchitects-v900-Block081-DeepTimeSubstrateAgnosticArchive]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  guild_and_deploy: guild='{rep.guild_name}' charter={rep.charter_verified_rate:.2f} "
        f"blocks={rep.base_blocks}->{rep.active_blocks_after_deploy} (l_live={rep.min_l_blocks_live}/4) "
        f"stages={rep.min_architect_stages_passed}/4 vaults={rep.vaults_covered} mirrors={rep.peer_mirrors_linked} "
        f"epochs/seed={rep.epochs_per_seed} bit_rot={rep.total_bit_rot_events} min_subs={rep.min_heterogeneous_substrates} "
        f"min_read={rep.min_cryptographic_readability:.4f} upg_sha={rep.upgraded_registry_sha256}"
    )
    print(
        f"  archival_and_defense: base={rep.mean_baseline_archival_survival:.4f} -> governed={rep.mean_governed_archival_survival:.4f} "
        f"(+{rep.mean_archival_lift:.4f}) mut_block={rep.mutation_block_rate:.2f} ledger={rep.deployment_ledger_verified_rate:.2f}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v900_architects_block081_b311())
