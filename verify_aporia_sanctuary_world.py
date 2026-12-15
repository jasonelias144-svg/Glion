"""Verification Suite 119: Brick 101 — The Clearing of Being (Aporia Sanctuary World) & Inexhaustible Question Contemplation."""

from __future__ import annotations

from model_avatar import AporiaSanctuaryWorld


def main() -> None:
    world = AporiaSanctuaryWorld()
    rep = world.run_contemplation_session()

    for r in rep.return_rows:
        print(
            f"  - R{r['return_index']} ({r['stratum_label']:<24}) | depth={r['depth_after']:.2f} "
            f"| wonder={r['wonder_after']:.2f} | mystery={r['remaining_mystery']:.3f} "
            f"| open={r['question_still_open']} | vetoed={r['premature_closures_vetoed']}"
        )

    assert rep.returns_completed == 6
    assert rep.max_recursion_order == 6
    assert rep.final_depth > 0.90
    assert rep.min_wonder >= 0.85
    assert rep.final_remaining_mystery >= AporiaSanctuaryWorld.MIN_REMAINING_MYSTERY
    assert rep.question_remains_permanently_open is True
    assert rep.contemplative_yield > rep.premature_closure_baseline_yield * 4.0
    assert rep.aporia_ia_ratio > 4.0
    assert rep.premature_closures_vetoed == 12
    assert rep.engrams_stored == 6
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 101 Clearing of Being / Aporia Sanctuary (Suite 119): "
        f"returns=6, depth={rep.initial_depth:.2f}->{rep.final_depth:.2f}, wonder={rep.min_wonder:.2f}->{rep.final_wonder:.2f}, "
        f"mystery={rep.final_remaining_mystery:.3f} (permanently_open={rep.question_remains_permanently_open}), "
        f"yield={rep.contemplative_yield:.4f} vs closed={rep.premature_closure_baseline_yield:.4f} (IA_aporia={rep.aporia_ia_ratio:.4f}), "
        f"closures_vetoed={rep.premature_closures_vetoed}, leaks=0"
    )


if __name__ == "__main__":
    main()
