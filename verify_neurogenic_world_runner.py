"""Verification Suite 45: Failure-Driven Neurogenic Escalation in OpenEndedChallengeWorld over Live HTTP Specialists."""

from __future__ import annotations

from sim_env import NeurogenicWorldRunner


def main() -> None:
    runner = NeurogenicWorldRunner(failure_threshold=2, seed=42)
    report = runner.run_live_http_climb(target_levels=10)

    assert report.levels_solved == 10
    assert report.final_level_queued == 11
    assert len(report.escalations) == 2
    assert report.escalations[0].trigger_level == 4
    assert report.escalations[0].graduated_specialist == "mid_http"
    assert report.escalations[1].trigger_level == 8
    assert report.escalations[1].graduated_specialist == "frontier_http"
    assert report.http_calls_total >= 14  # 10 solves + 4 ceiling failures before graduations
    assert report.final_g_index > report.initial_g_index

    grad_summary = [f"L{e.trigger_level}:{e.failed_specialist}->{e.graduated_specialist}" for e in report.escalations]
    print(
        f"[PASS] Glion HTTP Neurogenic Open-Ended Climb: solved=L1..L{report.levels_solved} "
        f"(queued=L{report.final_level_queued}) | graduations={grad_summary} | "
        f"http_calls={report.http_calls_total} | "
        f"G(init)={report.initial_g_index:.2f} -> G(final)={report.final_g_index:.2f}"
    )
    print("All Glion HTTP Failure-Driven Neurogenic Escalation checks passed.")


if __name__ == "__main__":
    main()
