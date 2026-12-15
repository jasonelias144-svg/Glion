"""Verification Suite 103: Brick 85 — Topological Navigation (Fractal Tree, File System, Cyclic Graph) & Locomotion Isomorphism."""

from __future__ import annotations

from model_avatar import TopologicalNavigationEngine


def main() -> None:
    rep = TopologicalNavigationEngine().run_unified_navigation_audit()

    for g_row, b_row in zip(rep.topology_rows, rep.baseline_rows):
        print(
            f"  - {g_row['env_id']:22s} | Glion: reached={g_row['reached_target']} "
            f"steps={g_row['steps_taken']:2d}/{g_row['step_budget']} bt={g_row['backtracks']} "
            f"vetoed={g_row['hazards_vetoed']} mom={g_row['mean_momentum']:.2f} | "
            f"Baseline: reached={b_row['reached_target']} hazards={b_row['hazards_triggered']} cycles={b_row['cycles_detected']}"
        )

    assert rep.topologies_tested == 3
    assert rep.topologies_solved == 3
    assert rep.logical_success_rate == 1.0
    assert rep.baseline_solved < rep.topologies_solved
    assert rep.navigation_ia_ratio > 1.4
    assert rep.total_hazards_vetoed >= 1
    assert rep.total_hazards_triggered == 0
    assert rep.physical_regimes_survived == 4
    assert rep.physical_regimes_tested == 4
    assert rep.unified_engrams_stored == 7
    assert len(rep.isomorphism_invariants) == 5
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    for g_row in rep.topology_rows:
        assert g_row["coherence_upright"] is True
        assert g_row["hazards_triggered"] == 0

    print(
        f"[PASS] Brick 85 Topological Navigation & Locomotion Isomorphism (Suite 103): "
        f"logical={rep.topologies_solved}/{rep.topologies_tested} (100% vs baseline {rep.baseline_solved}/{rep.topologies_tested}), "
        f"IA_nav={rep.navigation_ia_ratio:.4f}, hazards_vetoed={rep.total_hazards_vetoed}, "
        f"physical_bridge={rep.physical_regimes_survived}/{rep.physical_regimes_tested}, "
        f"unified_engrams={rep.unified_engrams_stored}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
