"""Clean-room verifier for Brick 275 (Suite 292): Glion[DocForge-LRL3CoreSpecBlocks]."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim_env.lrl3_core_spec_blocks_benchmark_b275 import run_lrl3_core_spec_blocks_benchmark


def verify_v840_lrl3_core_spec_blocks_b275() -> int:
    rep = run_lrl3_core_spec_blocks_benchmark()
    gates = {
        "G1_cumulative_36_blocks_5_docs": (
            rep.total_blocks_registered == 36
            and rep.new_blocks_registered == 4
            and rep.distinct_origin_documents == 5
            and rep.lrl3_total_blocks == 4
            and rep.cadence_segments_detected == 4
        ),
        "G2_provenance_and_anti_halluc": (
            rep.mean_provenance_accuracy >= 1.0
            and rep.mean_hallucination_rejection >= 1.0
        ),
        "G3_guild_crucible_repair_quarantine": (
            rep.mean_crucible_pass_rate >= 1.0
            and rep.total_self_repairs >= 10
            and rep.total_saboteur_blocks >= 10
        ),
        "G4_mdl_ast_compression": rep.mean_ast_nodes_saved >= 30.0,
        "G5_three_tier_resilience_lift": (
            rep.mean_full36_resilience > rep.mean_stack32_resilience > rep.mean_baseline_resilience
            and rep.mean_lrl3_marginal_lift >= 0.25
            and rep.mean_total_resilience_lift >= 0.60
        ),
        "G6_shell_safety_and_restore": (
            rep.safety_leaks == 0
            and rep.max_hot_cache <= 16
            and rep.max_state_bytes <= 1024
            and rep.restore_exact
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print(f"Suite 292 / Brick 275 — Glion[DocForge-LRL3CoreSpecBlocks]: {passed}/{total} gates")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  blocks={rep.total_blocks_registered} (+{rep.new_blocks_registered} LRL_3-W1, "
        f"lrl3_total={rep.lrl3_total_blocks}, docs={rep.distinct_origin_documents}, "
        f"reg_sha={rep.block_registry_sha256})"
    )
    print(
        f"  prov={rep.mean_provenance_accuracy:.4f} halluc_rej={rep.mean_hallucination_rejection:.4f} "
        f"crucible={rep.mean_crucible_pass_rate:.4f} repairs={rep.total_self_repairs} "
        f"saboteur_blocks={rep.total_saboteur_blocks} ast_saved={rep.mean_ast_nodes_saved:.1f}"
    )
    print(
        f"  resilience: base={rep.mean_baseline_resilience:.4f} -> "
        f"stack32={rep.mean_stack32_resilience:.4f} -> full36={rep.mean_full36_resilience:.4f} "
        f"(lrl3_marginal=+{rep.mean_lrl3_marginal_lift:.4f}, total=+{rep.mean_total_resilience_lift:.4f})"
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
    print("\nCumulative BlockRegistry Evaluation Table (BLOCK-001..BLOCK-036):")
    print(rep.eval_summary)
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(verify_v840_lrl3_core_spec_blocks_b275())
