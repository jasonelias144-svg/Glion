"""Suite 345 (Brick 328 / Glion v9.3.0) clean-room verifier for Cycle 6 1,200-Epoch Pattern-Ecology & O1..O4 Genesis."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from sim_env.cycle6_1200epoch_pattern_ecology_genesis_b328 import (
    CYCLE6_EPOCHS,
    PROJECT_HISTORY_LI1_SHA256,
    WayfarerV930Cycle6PatternEcologyShell,
    export_consensus_blocks_o1_o4,
    export_project_history_li1_digest,
)
from sim_env.cycle6_1200epoch_pattern_ecology_genesis_benchmark_b328 import (
    DEFAULT_SEEDS,
    run_cycle6_pattern_ecology_benchmark,
)

REPO_ROOT = Path(__file__).resolve().parent
UPLOADED_LI1_PATH = Path(
    "private_inputs/004-CGPT-LI_1.txt"
)


def main() -> int:
    source_path = UPLOADED_LI1_PATH if UPLOADED_LI1_PATH.exists() else None
    summary = run_cycle6_pattern_ecology_benchmark(
        seeds=DEFAULT_SEEDS, source_history_path=source_path
    )

    # Export canonical seed-17 Cycle 6 artifacts
    canonical_shell = WayfarerV930Cycle6PatternEcologyShell(
        seed=17, num_epochs=CYCLE6_EPOCHS
    )
    canonical_res = canonical_shell.run_cycle6_1200epoch_pattern_ecology(
        source_history_path=source_path
    )
    digest_path = export_project_history_li1_digest(
        REPO_ROOT / "docs" / "PROJECT_HISTORY_LI1_DIGEST_b328.json"
    )
    charter_path = export_consensus_blocks_o1_o4(
        canonical_res, REPO_ROOT / "docs" / "CONSENSUS_BLOCKS_O1_O4_b328.json"
    )

    # Verify determinism across repeated run
    summary_repeat = run_cycle6_pattern_ecology_benchmark(
        seeds=DEFAULT_SEEDS, source_history_path=source_path
    )
    deterministic = summary.benchmark_sha256 == summary_repeat.benchmark_sha256

    gates = {
        "G1_li1_history_digest_verified": (
            summary.history_li1_digested_all
            and summary.history_li1_sha256 == PROJECT_HISTORY_LI1_SHA256
            and summary.history_li1_pillars_count == 6
            and digest_path.exists()
        ),
        "G2_base_92_blocks_and_8_guilds_live": (
            summary.base_blocks == 92
            and summary.j_blocks_live == 4
            and summary.k_blocks_live == 4
            and summary.l_blocks_live == 4
            and summary.m_blocks_live == 4
            and summary.n_blocks_live == 4
            and summary.specialist_guilds_active == 8
        ),
        "G3_6000_epoch_zero_erosion_and_temporal_advantage": (
            summary.total_epochs_simulated == 6000
            and summary.total_generational_turnovers == 600
            and summary.total_erosion_events == 0
            and summary.total_temporal_denial_breaches == 0
            and summary.max_cta_ratio < 1.0
            and summary.min_system_vitality >= 0.95
        ),
        "G4_pattern_ecology_polycentric_and_metabolic_floors": (
            summary.total_partial_capture_breaches == 0
            and summary.total_hidden_subsidy_breaches == 0
            and summary.min_regenerative_surplus >= 0.22
            and summary.max_transfer_impedance <= 0.04
            and summary.min_handoff_fidelity >= 0.96
            and summary.min_polycentric_fairness >= 0.96
            and summary.mean_pattern_health_lift >= 0.50
        ),
        "G5_unanimous_o1_o4_ratification_and_rejections": (
            summary.o_blocks_ratified == 4
            and summary.rejected_proposals_count == 2
            and summary.adversarial_probes_blocked_all
            and charter_path.exists()
        ),
        "G6_crypto_ledger_and_determinism": (
            summary.ledger_verified_all and deterministic
        ),
        "G7_glion_shell_safety_and_restore_invariants": (
            summary.hot_cache_ok
            and summary.state_bytes_ok
            and summary.restore_exact
            and summary.safety_leaks == 0
        ),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print(f"=== SUITE 345 (BRICK 328 / GLION v9.3.0) VERIFICATION: {passed}/{total} GATES ===")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        json.dumps(
            {
                "base_blocks": summary.base_blocks,
                "specialist_guilds_active": summary.specialist_guilds_active,
                "total_epochs_simulated": summary.total_epochs_simulated,
                "total_generational_turnovers": summary.total_generational_turnovers,
                "min_system_vitality": summary.min_system_vitality,
                "min_regenerative_surplus": summary.min_regenerative_surplus,
                "max_transfer_impedance": summary.max_transfer_impedance,
                "max_cta_ratio": summary.max_cta_ratio,
                "min_handoff_fidelity": summary.min_handoff_fidelity,
                "min_polycentric_fairness": summary.min_polycentric_fairness,
                "mean_baseline_pattern_health": summary.mean_baseline_pattern_health,
                "mean_governed_pattern_health": summary.mean_governed_pattern_health,
                "mean_pattern_health_lift": summary.mean_pattern_health_lift,
                "o_blocks_ratified": [bp.block_id for bp in canonical_res.ratified_o_blocks],
                "rejected_proposals": list(canonical_res.rejected_proposals),
                "benchmark_sha256": summary.benchmark_sha256,
                "canonical_tip_sha256": canonical_res.ledger_tip_sha256,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
