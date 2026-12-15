"""Verification Suite 90: Brick 72 — Long-Horizon Sleep-Dream Creative Incubation & Serendipity Engine."""

from __future__ import annotations

from model_avatar import DreamIncubationEngine


def main() -> None:
    rep = DreamIncubationEngine().run_default_benchmark()

    assert rep.gems_in_lake == 5
    assert rep.dream_pairs_recombined == 10
    assert rep.breakthroughs_promoted >= 1
    assert rep.dream_hallucinations_tossed >= 4
    assert rep.incubated_best_score > rep.awake_only_best_score
    assert rep.incubation_gain_ratio > 1.0
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    # Ensure every pair involving fever_dream_paradox was tossed upon waking
    for row in rep.candidate_rows:
        if "fever_dream_paradox" in row["source_domains"]:
            assert row["disposition"] == "discarded_dream_noise"

    print(
        f"[PASS] Brick 72 Sleep-Dream Incubation & Serendipity: "
        f"gems={rep.gems_in_lake}, pairs={rep.dream_pairs_recombined}, "
        f"promoted={rep.breakthroughs_promoted}, tossed={rep.dream_hallucinations_tossed}, "
        f"awake_only={rep.awake_only_best_score:.4f} -> incubated={rep.incubated_best_score:.4f} "
        f"(IA_inc={rep.incubation_gain_ratio:.4f}), best='{rep.best_breakthrough_title}', "
        f"truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
