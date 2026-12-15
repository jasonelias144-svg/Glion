"""Verification Suite 124: Brick 106 — PhilosophicalSpectrumSynthesizer (Unified 5-Engine Synthesis on One Organism)."""

from __future__ import annotations

from model_avatar import PhilosophicalSpectrumSynthesizer


def main() -> None:
    synth = PhilosophicalSpectrumSynthesizer()
    rep = synth.run_unified_spectrum()

    assert rep.aporia_permanently_open is True
    assert rep.aporia_remaining_mystery >= 0.50
    assert rep.identity_planks_replaced >= 0.85
    assert rep.phronesis_rawlsian_floor >= 0.70
    assert rep.spiral_final_f1 == 1.0
    assert rep.unified_spectrum_coherence >= 0.90
    assert rep.spectrum_ia_ratio >= 2.70
    assert rep.shared_lake_engrams_total >= 24
    assert rep.bridge_insights_synthesized == 3
    assert rep.spectrum_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 106 PhilosophicalSpectrumSynthesizer (Suite 124): "
        f"S_spec={rep.unified_spectrum_coherence:.4f} vs silo={rep.siloed_single_pole_baseline:.4f} "
        f"(IA_spec={rep.spectrum_ia_ratio:.4f}), bridges={rep.bridge_insights_synthesized}/3, "
        f"shared_engrams={rep.shared_lake_engrams_total}, vetoed={rep.spectrum_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
