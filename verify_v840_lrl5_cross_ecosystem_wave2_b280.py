"""Clean-room verifier for Brick 280 (Suite 297): Glion[DocForge-LRL5CrossEcosystemWave2]."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.lrl5_cross_ecosystem_wave2_benchmark_b280 import (
    run_lrl5_cross_ecosystem_wave2_benchmark,
)


def verify_v840_lrl5_cross_ecosystem_wave2_b280() -> int:
    rep = run_lrl5_cross_ecosystem_wave2_benchmark()
    gates = {
        "G1_cumulative_60_blocks_7_docs_12_lrl5_blocks": (
            rep.total_blocks_registered == 60
            and rep.new_blocks_registered == 6
            and rep.distinct_origin_documents == 7
            and rep.lrl5_total_blocks == 12
            and rep.cadence_segments_detected == 6
            and len(set(rep.ecosystem_targets_covered)) == 6
        ),
        "G2_provenance_and_anti_halluc": (
            rep.mean_provenance_accuracy >= 1.0
            and rep.mean_hallucination_rejection >= 1.0
        ),
        "G3_guild_crucible_repair_quarantine": (
            rep.mean_crucible_pass_rate >= 1.0
            and rep.total_self_repairs >= 30
            and rep.total_saboteur_blocks >= 30
        ),
        "G4_mdl_ast_compression": rep.mean_ast_nodes_saved >= 100.0,
        "G5_three_tier_resilience_lift": (
            rep.mean_full60_resilience > rep.mean_stack54_resilience > rep.mean_baseline_resilience
            and rep.mean_lrl5_wave2_marginal_lift >= 0.25
            and rep.mean_total_resilience_lift >= 0.60
        ),
        "G6_cross_ecosystem_and_contrapunctus_world_lift": (
            rep.mean_myconet_standing_lift >= 0.55
            and rep.mean_mycolink_consent_lift >= 0.55
            and rep.mean_glion_closure_lift >= 0.55
            and rep.mean_neuromod_depth_lift >= 0.55
            and rep.mean_existing_worlds_mirror_lift >= 0.55
            and rep.mean_contrapunctus_world_lift >= 0.55
            and rep.mean_contrapunctus_governed_coherence > rep.mean_contrapunctus_baseline_coherence + 0.55
            and rep.total_contrapunctus_sync_collapses_prevented >= 20
        ),
        "G7_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 297 / Brick 280 — Glion[DocForge-LRL5CrossEcosystemWave2]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  blocks={rep.total_blocks_registered} (+{rep.new_blocks_registered} LRL_5-W2, "
        f"lrl5_total={rep.lrl5_total_blocks}, docs={rep.distinct_origin_documents}, "
        f"ecosystems={len(set(rep.ecosystem_targets_covered))}, reg_sha={rep.block_registry_sha256})"
    )
    print(
        f"  prov={rep.mean_provenance_accuracy:.4f} halluc_rej={rep.mean_hallucination_rejection:.4f} "
        f"crucible={rep.mean_crucible_pass_rate:.4f} repairs={rep.total_self_repairs} "
        f"saboteur_blocks={rep.total_saboteur_blocks} ast_saved={rep.mean_ast_nodes_saved:.1f}"
    )
    print(
        f"  resilience: base={rep.mean_baseline_resilience:.4f} -> "
        f"stack54={rep.mean_stack54_resilience:.4f} -> full60={rep.mean_full60_resilience:.4f} "
        f"(w2_marginal=+{rep.mean_lrl5_wave2_marginal_lift:.4f}, total=+{rep.mean_total_resilience_lift:.4f})"
    )
    print(
        f"  ecosystem_lifts: MycoNets=+{rep.mean_myconet_standing_lift:.4f} MycoLink=+{rep.mean_mycolink_consent_lift:.4f} "
        f"Glion=+{rep.mean_glion_closure_lift:.4f} NeuroMod=+{rep.mean_neuromod_depth_lift:.4f} "
        f"ExistingWorlds=+{rep.mean_existing_worlds_mirror_lift:.4f} NewWorld(Contrapunctus)=+{rep.mean_contrapunctus_world_lift:.4f} "
        f"(mean=+{rep.mean_ecosystem_lift:.4f})"
    )
    print(
        f"  contrapunctus_world: baseline_coherence={rep.mean_contrapunctus_baseline_coherence:.4f} -> "
        f"governed_coherence={rep.mean_contrapunctus_governed_coherence:.4f} "
        f"sync_collapses_prevented={rep.total_contrapunctus_sync_collapses_prevented}"
    )
    print(
        f"  safety: leaks={rep.safety_leaks} hot_cache={rep.max_hot_cache} "
        f"state_bytes={rep.max_state_bytes} restore_exact={rep.restore_exact} "
        f"result_sha256={rep.result_sha256}"
    )
    if rep.live_file_scan is not None:
        ls = rep.live_file_scan
        print(
            f"  live_full_scan: lines={ls['total_lines']} "
            f"anchors_matched={ls['matched_anchors']}/{ls['total_anchors']}"
        )
    print("\nCumulative BlockRegistry Evaluation Table (BLOCK-055..BLOCK-060):")
    for line in rep.eval_summary.splitlines():
        if line.startswith("BLOCK_ID") or any(line.startswith(f"BLOCK-0{i}") for i in range(55, 61)):
            print(line)
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v840_lrl5_cross_ecosystem_wave2_b280())
