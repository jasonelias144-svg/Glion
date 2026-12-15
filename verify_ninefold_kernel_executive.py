"""Verification Suite 143: Brick 125 — Ninefold Kernel Executive Loop & Fivefold Heart Capstone."""

from __future__ import annotations

from model_avatar import NinefoldKernelExecutiveEngine


def main() -> None:
    engine = NinefoldKernelExecutiveEngine()
    try:
        rep = engine.run_ninefold_kernel_session(session_id="verify_ninefold_kernel_brick125")
    finally:
        engine.close()

    assert rep.stages_completed == 9
    assert rep.codex_subsystems_unified == 3
    assert rep.kernel_geometric_integrity_k >= 0.95
    assert rep.fivefold_heart_balance_h5 >= 0.95
    assert rep.kernel_ia_vs_best_baseline >= 2.30
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_kernel_verified is True
    assert rep.kernel_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 125 Ninefold Kernel Executive Capstone (Suite 143): "
        f"stages={rep.stages_completed}/9, unified={rep.codex_subsystems_unified}/3, "
        f"K_nine={rep.kernel_geometric_integrity_k:.4f}, H5={rep.fivefold_heart_balance_h5:.4f} "
        f"vs (blind={rep.blind_action_baseline_k:.4f}, closed={rep.closed_dogma_baseline_k:.4f}, "
        f"IA_kernel={rep.kernel_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_kernel_verified}, "
        f"vetoed={rep.kernel_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
