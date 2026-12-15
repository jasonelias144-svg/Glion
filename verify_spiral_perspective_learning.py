"""Verification Suite 115: Brick 97 — Data, Worldview-Informed Perspective & Spiral Method Re-Interpretation."""

from __future__ import annotations

from model_avatar import SpiralPerspectiveEngine


def main() -> None:
    engine = SpiralPerspectiveEngine()
    rep = engine.run_spiral_reflection()

    for ps in rep.pass_summaries:
        print(
            f"  - Pass {ps['pass_index']} ({ps['lens_label']:<42}) | wv_clarity={ps['worldview_clarity']:.3f} "
            f"| giant={ps['giant_component_ratio']:.2f} | mean_F1={ps['mean_fidelity_f1']:.4f} "
            f"| recognized={ps['total_patterns_recognized']} (+{ps['newly_surfaced_patterns_count']} new) | fp={ps['false_positives_total']}"
        )

    assert rep.artifacts_reviewed == 6
    assert rep.spiral_passes == 3
    assert rep.pass1_mean_f1 < rep.pass2_mean_f1 < rep.pass3_mean_f1
    assert rep.pass3_mean_f1 >= 0.95
    assert rep.spiral_ia_ratio > 2.0
    assert rep.total_new_patterns_on_revisit >= 10
    assert rep.false_pattern_apophenia_count == 0
    assert rep.raw_data_integrity_verified is True
    assert rep.epistemic_hazards_vetoed == 2
    assert rep.engrams_stored == 3
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 97 Data, Worldview Perspective & Spiral Learning (Suite 115): "
        f"artifacts={rep.artifacts_reviewed}, F1={rep.pass1_mean_f1:.3f}->{rep.pass2_mean_f1:.3f}->{rep.pass3_mean_f1:.3f} "
        f"(IA_spiral={rep.spiral_ia_ratio:.4f}), new_on_revisit={rep.total_new_patterns_on_revisit}, "
        f"apophenia={rep.false_pattern_apophenia_count}, raw_integrity={rep.raw_data_integrity_verified}, "
        f"vetoed={rep.epistemic_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
