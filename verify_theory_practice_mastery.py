"""Verification Suite 79: Brick 61 — Theory <-> Practice Mastery Loop, Draft-Edit-Rewrite & Varied Constrained Forms."""

from __future__ import annotations

from model_avatar import TheoryPracticeMasteryLoop


def main() -> None:
    report = TheoryPracticeMasteryLoop.run_mastery_comparison(cycles=10)

    # 1. Emergent Theory <-> Practice oscillation
    assert report.total_cycles == 10
    assert report.theory_cycles >= 4 and report.practice_cycles >= 4
    assert report.alternations >= 6

    # 2. Self-designed escalating complexity + varied constrained poetic forms
    assert len(report.unique_forms_practiced) >= 4
    assert report.complexity_escalated is True

    # 3. Draft -> Critique/Edit -> Rewrite strictly improves formal constraint fidelity
    assert report.total_rewrites_performed >= 4
    assert report.mean_draft_to_rewrite_gain > 0.15

    # 4. Balanced Theory <-> Practice strictly dominates pure theory or pure practice
    assert report.dominates_unbalanced is True
    assert report.alternating_final_mastery > report.theory_only_final_mastery
    assert report.alternating_final_mastery > report.practice_only_final_mastery
    assert report.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 61 Theory <-> Practice Mastery Loop: "
        f"cycles={report.total_cycles} (T={report.theory_cycles}, P={report.practice_cycles}, alternations={report.alternations}), "
        f"forms={len(report.unique_forms_practiced)} ({', '.join(report.unique_forms_practiced)}), "
        f"rewrites={report.total_rewrites_performed} (mean_fidelity_gain=+{report.mean_draft_to_rewrite_gain:.3f}), "
        f"mastery={report.alternating_final_mastery:.3f} vs "
        f"(theory_only={report.theory_only_final_mastery:.3f}, practice_only={report.practice_only_final_mastery:.3f}), "
        f"leaks={report.external_monologue_leaks}"
    )


if __name__ == "__main__":
    main()
