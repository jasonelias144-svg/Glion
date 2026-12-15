"""Verification suite for the chem_lang mathematical guarantees."""

from __future__ import annotations

from chem_lang import ChemicalField, CoreLexicon, ModulatedSpecialist, ModulationAlgebra


def test_commutator_and_rescue() -> None:
    s, g, theta = 1.2, 2.0, 0.5
    gap = ModulationAlgebra.commutator(s, g, theta)
    expected = theta * (1.0 - g)
    assert abs(gap - expected) < 1e-12, f"Expected {expected}, got {gap}"

    # Weak specialist below theta=0.5: silenced by Gamma o Theta, rescued by Theta o Gamma
    weak_s = 0.35
    sharpened = ModulationAlgebra.precision_sharpen(weak_s, g=2.0, theta=0.5)
    rescued = ModulationAlgebra.sensitivity_rescue(weak_s, g=2.0, theta=0.5)
    assert sharpened == 0.0 and abs(rescued - 0.20) < 1e-12
    print(f"[PASS] Test 1 — Commutator gap={gap:.3f} (exact), weak_s sharpen={sharpened:.2f} vs rescue={rescued:.2f}")


def test_inverted_u_and_ne_mode_flip() -> None:
    recs = CoreLexicon.default_receptors()
    peak_c, peak_net = 0.0, -1.0
    for step in range(151):
        c = step * 0.01
        net = recs["alpha2"].raw_occupancy(c) - recs["alpha1"].raw_occupancy(c)
        if net > peak_net:
            peak_c, peak_net = c, net
    assert 0.40 <= peak_c <= 0.48, f"Unexpected inverted-U peak at c={peak_c}"

    field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
    spec = ModulatedSpecialist("alt_coder", "code", lambda q: ("alt", 0.40), base_threshold=0.50)

    # Moderate tonic NE: alpha2 sharpens -> sub-threshold specialist stays silent
    field.set_level("code", "NE", 0.35)
    _, score_tonic = spec("fix bug", field)
    mode_tonic = spec.last_mode

    # Phasic NE spike: alpha1 flips syntax -> sub-threshold specialist is rescued
    field.set_level("code", "NE", 1.20)
    _, score_burst = spec("fix bug", field)
    mode_burst = spec.last_mode

    assert mode_tonic == "precision_sharpen" and score_tonic == 0.0
    assert mode_burst == "sensitivity_rescue" and score_burst > 0.0
    print(
        f"[PASS] Test 2 — Inverted-U peak c={peak_c:.2f} (net={peak_net:.3f}); "
        f"NE mode flip: {mode_tonic}({score_tonic:.2f}) -> {mode_burst}({score_burst:.2f})"
    )


def test_desensitization_and_recovery() -> None:
    rec = CoreLexicon.default_receptors()["alpha1"]
    onset = rec.step(1.20, dt=1.0)
    adapted = onset
    for _ in range(9):
        adapted = rec.step(1.20, dt=1.0)
    for _ in range(8):
        rec.step(0.05, dt=1.0)
    recovered_r = rec.surface_fraction

    assert onset > 0.60 and adapted < onset * 0.50 and recovered_r > 0.70
    print(
        f"[PASS] Test 3 — Desensitization: onset={onset:.3f} -> adapted={adapted:.3f}, "
        f"recovered surface R={recovered_r:.3f}"
    )


def test_coincidence_gating_and_signed_da() -> None:
    field = ChemicalField(["math", "code"], CoreLexicon.DEFAULT_TAUS)
    field.connect("math", "code", kappa=0.05)
    assert field.check_euler_stability(dt=1.0)

    active = ModulatedSpecialist("solver", "math", lambda q: ("42", 0.90))
    idle = ModulatedSpecialist("poet", "math", lambda q: ("haiku", 0.10))

    # Start with moderate tonic DA baseline
    field.set_level("math", "DA", 0.30, sync_baseline=True)
    active("2+2", field)
    idle("2+2", field)

    # Positive DA burst -> reinforces active specialist, leaves idle untouched
    field.set_level("math", "DA", 1.15)
    w_active_up = active.consolidate(field)
    w_idle_after_burst = idle.consolidate(field)
    assert w_active_up > 1.0 and w_idle_after_burst == 1.0

    # Negative DA dip below tonic baseline -> depresses active specialist weight
    field.set_level("math", "DA", 0.05)
    w_active_down = active.consolidate(field)
    assert w_active_down < w_active_up
    print(
        f"[PASS] Test 4 — Coincidence & signed DA: active 1.000 -> {w_active_up:.3f} (burst) "
        f"-> {w_active_down:.3f} (dip); idle stayed {w_idle_after_burst:.3f}"
    )


if __name__ == "__main__":
    test_commutator_and_rescue()
    test_inverted_u_and_ne_mode_flip()
    test_desensitization_and_recovery()
    test_coincidence_gating_and_signed_da()
    print("All chemical-language verification checks passed.")
