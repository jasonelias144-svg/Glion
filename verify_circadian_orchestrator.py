"""Verification Suite 93: Brick 75 — 24-Hour Circadian & Ultradian Oscillatory Master Orchestrator."""

from __future__ import annotations

from model_avatar import CircadianOrchestrator


def main() -> None:
    rep = CircadianOrchestrator().run_24h_cycle()

    assert rep.total_epochs == 8
    assert rep.unique_bands_dispatched == 5
    assert rep.unique_subsystems_dispatched == 5
    assert rep.post_sleep_adenosine < rep.peak_adenosine
    assert rep.adenosine_cleared_pct >= 70.0
    assert rep.burnout_prevented is True
    assert rep.mastery_end > rep.mastery_start
    assert rep.rem_breakthroughs_found >= 6
    assert rep.gamma_crises_verified >= 1
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    bands = [r["dominant_band"] for r in rep.epoch_rows]
    print(
        f"[PASS] Brick 75 24-Hour Circadian Orchestrator: "
        f"epochs={rep.total_epochs}, bands={bands} (5/5 bands, 5/5 subsystems), "
        f"adenosine={rep.peak_adenosine:.2f}->{rep.post_sleep_adenosine:.2f} (-{rep.adenosine_cleared_pct:.1f}%), "
        f"mastery={rep.mastery_start:.2f}->{rep.mastery_end:.3f}, "
        f"rem_breakthroughs={rep.rem_breakthroughs_found}, gamma_crises={rep.gamma_crises_verified}, "
        f"min_energy={rep.min_metabolic_energy:.2f}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
