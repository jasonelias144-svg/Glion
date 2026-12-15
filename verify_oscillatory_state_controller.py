"""Verification Suite 91: Brick 73 — Bio-Inspired Brainwave Oscillatory Mode-Switching & Theta-Gamma CFC."""

from __future__ import annotations

from model_avatar import OscillatoryStateController


def main() -> None:
    rep = OscillatoryStateController().run_situational_benchmark()

    assert rep.total_steps == 6
    assert rep.mode_switch_accuracy == 1.0
    assert rep.unique_bands_visited == 5
    assert rep.peak_theta_gamma_cfc >= 0.50
    assert rep.burnout_prevented is True
    assert rep.adaptive_net_score > rep.fixed_gamma_score
    assert rep.adaptive_net_score > rep.fixed_beta_score
    assert rep.adaptive_net_score > rep.fixed_theta_score
    assert rep.oscillatory_ia_ratio > 1.5
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    bands_seq = [r["dominant_band"] for r in rep.step_rows]
    print(
        f"[PASS] Brick 73 Brainwave Oscillatory Mode-Switching: "
        f"steps={rep.total_steps}, bands={bands_seq} (unique={rep.unique_bands_visited}/5, acc={rep.mode_switch_accuracy:.0%}), "
        f"peak_CFC_theta_gamma={rep.peak_theta_gamma_cfc:.4f}, min_energy={rep.min_metabolic_energy:.4f}, "
        f"adaptive={rep.adaptive_net_score:.4f} vs fixed(gamma={rep.fixed_gamma_score:.4f}, beta={rep.fixed_beta_score:.4f}, theta={rep.fixed_theta_score:.4f}) "
        f"[IA_osc={rep.oscillatory_ia_ratio:.4f}], truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
