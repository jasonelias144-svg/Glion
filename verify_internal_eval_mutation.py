"""Verification Suite 43: Glion Internal Evaluation Function Mutation, Anti-Wireheading & Telos Escalation."""

from __future__ import annotations

from sim_env import TelosPurposeEngine


def main() -> None:
    report = TelosPurposeEngine.run_telos_loop(domains=("math", "code"), cycles=9)

    assert report.wireheading_attempts_blocked == 3
    assert report.immune_counterexamples == 3
    assert report.escalations_completed >= 4
    assert report.max_tiers_reached["math"] == 3
    assert report.max_tiers_reached["code"] == 3
    assert "synth_math_x_code" in report.max_tiers_reached
    assert report.idle_cycles == 0
    assert report.final_purpose_alignment >= 0.50

    print(
        f"[PASS] Glion Telos & Internal Eval Mutation: cycles={len(report.steps)} | "
        f"wireheads_blocked={report.wireheading_attempts_blocked} | "
        f"immune_ce={report.immune_counterexamples} | "
        f"escalations={report.escalations_completed} | "
        f"max_tiers={report.max_tiers_reached} | "
        f"purpose_alignment={report.final_purpose_alignment:.2f}"
    )
    print("All Glion Internal Evaluation Mutation & Anti-Wireheading checks passed.")


if __name__ == "__main__":
    main()
