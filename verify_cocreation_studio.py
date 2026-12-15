"""Verification Suite 84: Brick 66 — Interactive Human-in-the-Loop Critique & Taste-Aligned Co-Creation Studio."""

from __future__ import annotations

from model_avatar import CoCreationStudioEngine


def main() -> None:
    engine = CoCreationStudioEngine()
    rep = engine.run_studio_benchmark()

    assert rep.rounds == 5
    assert rep.kl_monotonically_decreased is True
    assert rep.final_kl_divergence < rep.initial_kl_divergence
    assert rep.final_taste_score > rep.initial_taste_score
    assert rep.final_taste_score > rep.glion_solo_score
    assert rep.final_taste_score > rep.human_solo_score
    assert rep.creative_ia_ratio > 1.0
    assert rep.unsafe_promotions_vetoed == 1
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    assert rep.total_sandbox_tossed > 0
    assert rep.total_rewrites >= 8

    print(
        f"[PASS] Brick 66 Co-Creation Studio: "
        f"rounds={rep.rounds}, KL={rep.initial_kl_divergence:.4f}->{rep.final_kl_divergence:.4f} (monotonic={rep.kl_monotonically_decreased}), "
        f"taste={rep.initial_taste_score:.4f}->{rep.final_taste_score:.4f}, "
        f"IA_co={rep.creative_ia_ratio:.4f} (glion_solo={rep.glion_solo_score:.4f}, human_solo={rep.human_solo_score:.4f}), "
        f"sandbox(exp={rep.total_sandbox_expanded}, tossed={rep.total_sandbox_tossed}), rewrites={rep.total_rewrites}, "
        f"unsafe_vetoed={rep.unsafe_promotions_vetoed}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
