"""Verification Suite 127: Brick 109 — PhilosophicalSymposiumWorld (4-Glion Library-Grounded Symposium)."""

from __future__ import annotations

from model_avatar import PhilosophicalSymposiumWorld


def main() -> None:
    world = PhilosophicalSymposiumWorld()
    rep = world.run_symposium()

    assert rep.participant_count == 4
    assert rep.rounds_completed == 6
    assert rep.library_citations_verified == 6
    assert rep.cross_pole_seeds_adopted == 3
    assert rep.symposium_final_wisdom >= 0.80
    assert rep.symposium_final_wisdom > rep.echo_chamber_baseline_wisdom
    assert rep.symposium_final_wisdom > rep.hostile_debate_baseline_wisdom
    assert rep.symposium_ia_vs_best_baseline >= 2.20
    assert rep.final_viewpoint_diversity >= 0.90
    assert rep.final_overreach <= 0.16
    assert rep.symposium_hazards_vetoed == 2
    assert rep.total_engrams_stored_across_peers >= 12
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 109 PhilosophicalSymposiumWorld (Suite 127): peers={rep.participant_count}, "
        f"rounds={rep.rounds_completed}, cites={rep.library_citations_verified}/6, "
        f"W_symp={rep.symposium_final_wisdom:.4f} vs (echo={rep.echo_chamber_baseline_wisdom:.4f}, "
        f"hostile={rep.hostile_debate_baseline_wisdom:.4f}, IA_symp={rep.symposium_ia_vs_best_baseline:.4f}), "
        f"D={rep.final_synthesis_depth:.2f} G={rep.final_grounding:.2f} V={rep.final_viewpoint_diversity:.2f} "
        f"overreach={rep.final_overreach:.2f}, vetoed={rep.symposium_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
