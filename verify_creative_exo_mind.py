"""Verification Suite 82: Brick 64 — Unified Creative Exo-Mind (Epistemic Hunger + Exo-Depth + Sandbox + Mastery)."""

from __future__ import annotations

from model_avatar import CreativeExoMindSession


def main() -> None:
    rep = CreativeExoMindSession().run_unified_session(cycles=4)

    assert rep.total_cycles == 4
    assert rep.verified_creations == 4
    assert rep.exo_depths_used[-1] >= rep.exo_depths_used[0]  # Exo-depth escalates with form complexity
    assert rep.total_sandbox_expanded == 24
    assert rep.total_sandbox_tossed == 16
    assert rep.total_sandbox_archived == 4
    assert rep.total_rewrites >= 4
    assert rep.final_frontier_size > rep.initial_frontier_size
    assert rep.final_mastery > rep.initial_mastery * 3.0
    assert rep.sustained_non_zero_hunger is True
    assert rep.noise_traps_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 64 Unified Creative Exo-Mind: "
        f"cycles={rep.total_cycles}, exo_depths={list(rep.exo_depths_used)}, "
        f"sandbox(expanded={rep.total_sandbox_expanded}, tossed={rep.total_sandbox_tossed}, archived={rep.total_sandbox_archived}), "
        f"rewrites={rep.total_rewrites}, frontier={rep.initial_frontier_size}->{rep.final_frontier_size}, "
        f"mastery={rep.initial_mastery:.2f}->{rep.final_mastery:.3f}, "
        f"noise_vetoed={rep.noise_traps_vetoed}/2, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
