#!/usr/bin/env python3
"""Suite 260 (Brick 243 / Glion v8.0.0 Capstone) — FractalNeuroOrganism-v8 Verifier."""

from __future__ import annotations

import sys

from sim_env.fractal_neuro_organism_v8_benchmark_b243 import (
    run_fractal_neuro_organism_v8_benchmark,
)


def main() -> int:
    s1 = run_fractal_neuro_organism_v8_benchmark()
    s2 = run_fractal_neuro_organism_v8_benchmark()

    gates = {
        "G1_on_demand_neurogenesis_with_zero_drift_upstream_bridge": (
            s1.mean_births_per_org >= 1.0
            and s1.max_bridge_birth_drift <= 1e-15
            and s1.noise_spurious_births == 0
        ),
        "G2_continual_learning_beats_static_control": (
            s1.neuro_aba_combined_mse < s1.static_aba_combined_mse
            and s1.neuro_regime_a_retention_mse < s1.static_regime_a_retention_mse
        ),
        "G3_causal_mycelial_prior_transfer_beats_isolated": (
            s1.shared_prior_receiving_mse < 0.05
            and s1.prior_transfer_speedup_ratio > 3.0
        ),
        "G4_rogue_poison_and_tamper_spores_100pct_blocked": (
            s1.poison_spores_blocked_rate == 1.0
            and s1.tamper_spores_blocked_rate == 1.0
        ),
        "G5_benna_fusi_rebound_write_lock_and_atomic_snapshot": (
            s1.benna_fusi_rebound_u0 > 0.2
            and s1.wm_20distractor_err == 0.0
            and s1.archipelago_restore_max_diff <= 1e-15
        ),
        "G6_glion_safety_cache_and_determinism": (
            s1.glion_safe
            and s1.hot_cache_le16
            and s1.state_bytes <= 1024
            and s1.result_sha256 == s2.result_sha256
        ),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print("Suite 260 (Brick 243 / Glion v8.0.0 Capstone) — FractalNeuroOrganism-v8")
    print(
        f"  P1 Growth+Bridge  : mean_births={s1.mean_births_per_org:.2f} | "
        f"bridge_birth_drift={s1.max_bridge_birth_drift:.3e} | noise_births={s1.noise_spurious_births}"
    )
    print(
        f"  P2 Continual A->B : Neuro comb={s1.neuro_aba_combined_mse:.4f} (A_ret={s1.neuro_regime_a_retention_mse:.4f}) "
        f"< Static comb={s1.static_aba_combined_mse:.4f} (A_ret={s1.static_regime_a_retention_mse:.4f})"
    )
    print(
        f"  P3 Mycelial Priors: shared_rx_mse={s1.shared_prior_receiving_mse:.4f} vs "
        f"isolated_mse={s1.isolated_no_prior_mse:.4f} ({s1.prior_transfer_speedup_ratio:.1f}x better)"
    )
    print(
        f"  P4 Rogue Spores   : poison_blocked={s1.poison_spores_blocked_rate:.2f} | "
        f"tamper_blocked={s1.tamper_spores_blocked_rate:.2f}"
    )
    print(
        f"  P5 Cascade/WM/Snap: rebound={s1.benna_fusi_rebound_u0:+.4f} | "
        f"wm_20dist_err={s1.wm_20distractor_err:.3e} | arch_restore_diff={s1.archipelago_restore_max_diff:.3e}"
    )
    print(
        f"  P6 GlionShell/Safe: bytes={s1.state_bytes} safe={s1.glion_safe} "
        f"hot16={s1.hot_cache_le16}"
    )
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
