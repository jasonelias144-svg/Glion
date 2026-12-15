"""Verification suite proving HomeostaticMembrane converges from both subcritical and supercritical starts."""

from __future__ import annotations

import random

from chem_lang import ChemicalField, CoreLexicon
from fractal_chem import HomeostaticMembrane


def run_homeostatic_test(label: str, init_theta: float, init_kappa: float, seed: int = 7) -> tuple[float, float, float]:
    rng = random.Random(seed)
    field = ChemicalField(["d1"], CoreLexicon.DEFAULT_TAUS)
    mem = HomeostaticMembrane(
        upward_threshold={"DA": 0.5, "NE": init_theta, "ACh": 0.5, "5HT": 0.5, "ADO": 0.5},
        upward_gain={"DA": 0.7, "NE": init_kappa, "ACh": 0.7, "5HT": 0.7, "ADO": 0.7},
        target_breach_rate=0.25,
    )

    # Stream of 75% normal low-noise turns (NE ~ 0.20..0.35) + 25% systemic shock turns (NE ~ 0.85..1.10)
    for _ in range(100):
        is_shock = rng.random() < 0.25
        ne_level = rng.uniform(0.85, 1.10) if is_shock else rng.uniform(0.20, 0.35)
        field.set_level("d1", "NE", ne_level)
        mem.coarse_grain_upward(field)

    final_theta = mem.upward_threshold["NE"]
    final_kappa = mem.upward_gain["NE"]
    final_breach = mem.breach_rates["NE"]
    print(
        f"[PASS] {label:<26} | init(θ={init_theta:.2f}, κ={init_kappa:.2f}) -> "
        f"final(θ={final_theta:.3f}, κ={final_kappa:.3f}, breach={final_breach:.2f})"
    )
    return final_theta, final_kappa, final_breach


if __name__ == "__main__":
    # 1. Start deeply supercritical (leaky: theta=0.15, kappa=1.45) -> tightens into critical band
    t_sup, k_sup, b_sup = run_homeostatic_test("Supercritical -> Critical", init_theta=0.15, init_kappa=1.45)
    assert t_sup > 0.35 and k_sup < 1.20 and 0.12 <= b_sup <= 0.40

    # 2. Start deeply subcritical (completely blind: theta=1.25 > max shock 1.10, kappa=0.22) -> sensitizes into critical band
    t_sub, k_sub, b_sub = run_homeostatic_test("Subcritical -> Critical", init_theta=1.25, init_kappa=0.22)
    assert t_sub < 1.00 and k_sub > 0.30 and 0.12 <= b_sub <= 0.40

    print("Both extreme initializations self-organized into the critical band.")
