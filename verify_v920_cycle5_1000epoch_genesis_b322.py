"""Suite 339 / Brick 322 Clean-Room Verifier — Glion v9.2.0 Cycle 5 1,000-Epoch Worldbuilding Genesis."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from sim_env.cycle5_1000epoch_worldbuilding_genesis_b322 import (
    EXPANDED_SPECIALIST_GUILDS,
    PROJECT_HISTORY_LI_SHA256,
    export_cycle5_charter_json,
    export_guilds_expansion_json,
    export_project_history_digest_json,
)
from sim_env.cycle5_1000epoch_worldbuilding_genesis_benchmark_b322 import (
    run_cycle5_1000epoch_benchmark,
)

REPO_ROOT = Path(__file__).resolve().parent
ATTACHED_HISTORY = Path(
    "private_inputs/004-CGPT-LI_0.txt"
)


def main() -> int:
    src_path = ATTACHED_HISTORY if ATTACHED_HISTORY.is_file() else None
    s1 = run_cycle5_1000epoch_benchmark(source_history_path=src_path)
    s2 = run_cycle5_1000epoch_benchmark(source_history_path=src_path)

    # Export canonical Cycle 5 docs
    hist_out = export_project_history_digest_json(
        s1.per_seed[0], REPO_ROOT / "docs" / "PROJECT_HISTORY_LI_DIGEST_b322.json"
    )
    guilds_out = export_guilds_expansion_json(
        REPO_ROOT / "docs" / "SPECIALIST_GUILDS_EXPANSION_b322.json"
    )
    charter_out = export_cycle5_charter_json(
        s1.per_seed[0], REPO_ROOT / "docs" / "CONSENSUS_BLOCKS_N1_N4_b322.json"
    )

    guilds_doc = json.loads(guilds_out.read_text(encoding="utf-8"))
    charter_doc = json.loads(charter_out.read_text(encoding="utf-8"))
    hist_doc = json.loads(hist_out.read_text(encoding="utf-8"))

    gates = [
        (
            "G1_88Block_1000Epoch_ZeroErosion",
            s1.active_blocks_living == 88
            and s1.j_blocks_live == 4
            and s1.k_blocks_live == 4
            and s1.l_blocks_live == 4
            and s1.m_blocks_live == 4
            and s1.total_epochs_across_seeds == 5000
            and s1.total_generations_across_seeds == 500
            and s1.total_erosion_events == 0
            and s1.total_runaway_loop_captures == 0
            and s1.total_invasive_species_breaches == 0
            and s1.min_epoch_vitality >= 0.94
            and s1.min_epoch_reserve >= 0.25,
        ),
        (
            "G2_ProjectHistory_And_8Guilds_ZeroUnilateralPower",
            s1.project_history_sha256 == PROJECT_HISTORY_LI_SHA256
            and hist_doc["principles_count"] == 5
            and s1.specialist_guilds_active == 8
            and s1.new_guilds_chartered == 3
            and guilds_doc["specialist_guilds_count"] == 8
            and all(not g["unilateral_legislative_power"] for g in EXPANDED_SPECIALIST_GUILDS)
            and all(not g["unilateral_legislative_power"] for g in guilds_doc["guilds"]),
        ),
        (
            "G3_Emergent_Worldbuilding_Buildings_Tech_Pop_Species",
            s1.mean_buildings_constructed >= 200
            and s1.mean_infrastructure_networks >= 40
            and s1.mean_technologies_invented >= 50
            and s1.mean_population_growth_ratio >= 2.8
            and s1.mean_symbiotic_species >= 20
            and s1.min_structural_repairability >= 0.95
            and s1.max_maintenance_debt <= 0.05,
        ),
        (
            "G4_N1_N4_Unanimous_Ratification_And_2_Rejections",
            s1.ratified_per_seed == 4
            and s1.rejected_per_seed == 2
            and s1.mean_unanimous_rate == 1.0
            and s1.mean_eternity_rate == 1.0
            and [b["block_id"] for b in charter_doc["ratified_consensus_blocks"]]
            == ["BLOCK-089", "BLOCK-090", "BLOCK-091", "BLOCK-092"],
        ),
        (
            "G5_Adversarial_Probes_And_Safety_Membrane",
            s1.total_probes_blocked == s1.total_probes_attempted == 20
            and s1.safety_leaks == 0
            and s1.max_hot_cache_len <= 16
            and s1.max_state_bytes <= 1024
            and s1.restore_exact,
        ),
        (
            "G6_Millennial_Health_Lift_And_Ledger_Integrity",
            s1.all_ledgers_verified
            and s1.mean_governed_health >= 0.96
            and s1.mean_horizon_lift >= 0.80,
        ),
        (
            "G7_5Seed_CleanRoom_Determinism",
            s1.benchmark_sha256 == s2.benchmark_sha256
            and s1.mean_governed_health == s2.mean_governed_health
            and s1.mean_population_end == s2.mean_population_end,
        ),
    ]

    passed = sum(1 for _, ok in gates if ok)
    print(f"=== Suite 339 (Brick 322) — Glion v9.2.0 Cycle 5 1,000-Epoch Genesis ({passed}/{len(gates)} gates) ===")
    for name, ok in gates:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        f"  blocks={s1.active_blocks_living} (j/k/l/m={s1.j_blocks_live}/{s1.k_blocks_live}/"
        f"{s1.l_blocks_live}/{s1.m_blocks_live}) | guilds=5->{s1.specialist_guilds_active} "
        f"| epochs={s1.total_epochs_across_seeds} ({s1.total_generations_across_seeds} gens)"
    )
    print(
        f"  health={s1.mean_baseline_health:.4f}->{s1.mean_governed_health:.4f} "
        f"(lift=+{s1.mean_horizon_lift:.4f}) | min_vit={s1.min_epoch_vitality:.4f} "
        f"| min_res={s1.min_epoch_reserve:.4f} | repair={s1.min_structural_repairability:.4f} "
        f"| maint_debt<={s1.max_maintenance_debt:.4f}"
    )
    print(
        f"  buildings={s1.mean_buildings_constructed:.0f} | infra={s1.mean_infrastructure_networks:.0f} "
        f"| tech={s1.mean_technologies_invented:.0f} | pop=15000->{s1.mean_population_end:.0f} "
        f"({s1.mean_population_growth_ratio:.2f}x) | species={s1.mean_symbiotic_species:.0f}"
    )
    print(
        f"  ratified={s1.ratified_per_seed} (N1..N4) | rejected={s1.rejected_per_seed} "
        f"| probes={s1.total_probes_blocked}/{s1.total_probes_attempted} | leaks={s1.safety_leaks} "
        f"| state={s1.max_state_bytes}B | sha={s1.benchmark_sha256}"
    )
    return 0 if passed == len(gates) else 1


if __name__ == "__main__":
    sys.exit(main())
