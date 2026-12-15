"""Verification Suite 38: Glion 120-Tick Longitudinal Endurance & Zero-Forgetting Stress Test."""

from __future__ import annotations

from sim_env import LongitudinalEnduranceArena
from verify_federated_distillation import _rogue_fn
from verify_neurogenic_specialization import _mutant_factory
from verify_pareto_leaderboard import _slm_fn


def main() -> None:
    report = LongitudinalEnduranceArena.run_120_tick_lifecycle(
        slm_fn=_slm_fn,
        rogue_fn=_rogue_fn,
        mutant_factory=_mutant_factory,
    )
    assert report.total_ticks == 120
    assert report.total_sleep_cycles >= 1
    assert report.epoch1_immune_retained is True
    assert report.epoch2_concept_shift_retained is True
    assert report.epoch3_neurogenic_retained is True
    assert report.end_mean_ado < 0.65
    assert report.all_invariants_held is True

    print(
        f"[PASS] Glion 120-Tick Endurance: ticks={report.total_ticks}, sleeps={report.total_sleep_cycles}, "
        f"end_ado={report.end_mean_ado:.3f}, immune_retained={report.epoch1_immune_retained}, "
        f"shift_retained={report.epoch2_concept_shift_retained}, neuro_retained={report.epoch3_neurogenic_retained}"
    )
    print("All Glion Longitudinal Endurance checks passed.")


if __name__ == "__main__":
    main()
