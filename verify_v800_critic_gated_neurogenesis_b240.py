#!/usr/bin/env python3
"""Suite 257 (Brick 240 / Glion v8.0.0) — CriticGated-Neurogenesis Verifier."""

from __future__ import annotations

import sys

from sim_env.critic_gated_neurogenesis_benchmark_b240 import run_critic_gated_neurogenesis_benchmark


def main() -> int:
    s1 = run_critic_gated_neurogenesis_benchmark()
    s2 = run_critic_gated_neurogenesis_benchmark()

    gates = {
        "G1_critic_causal_governance_and_zero_drift_birth": (
            s1.critic_enabled_births >= 1.0
            and s1.critic_disabled_births == 0
            and s1.max_birth_drift <= 1e-15
        ),
        "G2_noise_immunity_diagnose_before_growing": (
            s1.noise_spurious_births == 0
        ),
        "G3_continual_aba_beats_matched_static_and_no_growth": (
            s1.critic_aba_combined_mse < s1.static_matched_combined_mse
            and s1.critic_aba_combined_mse < s1.no_growth_combined_mse
            and s1.critic_regime_a_retention_mse < s1.static_regime_a_retention_mse
        ),
        "G4_causal_apoptosis_prunes_redundant_units": (
            s1.mean_units_pruned >= 2.0
            and s1.prune_mse_delta < 1e-3
        ),
        "G5_full_lifecycle_snapshot_restore_continuity": (
            s1.restore_max_diff <= 1e-15
        ),
        "G6_glion_safety_cache_and_determinism": (
            s1.glion_safe
            and s1.hot_cache_le16
            and s1.state_bytes <= 768
            and s1.result_sha256 == s2.result_sha256
        ),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print("Suite 257 (Brick 240 / Glion v8.0.0) — CriticGated-Neurogenesis")
    print(
        f"  P1 Critic Births  : enabled={s1.critic_enabled_births:.2f} vs disabled={s1.critic_disabled_births} "
        f"| max_birth_drift={s1.max_birth_drift:.3e}"
    )
    print(f"  P2 Noise Immunity : spurious_births={s1.noise_spurious_births}")
    print(
        f"  P3 Continual A->B : CriticGated comb={s1.critic_aba_combined_mse:.4f} (A_ret={s1.critic_regime_a_retention_mse:.4f}) "
        f"< StaticMatched comb={s1.static_matched_combined_mse:.4f} (A_ret={s1.static_regime_a_retention_mse:.4f}) "
        f"& NoGrowth comb={s1.no_growth_combined_mse:.4f}"
    )
    print(
        f"  P4 Apoptosis Prune: mean_pruned={s1.mean_units_pruned:.2f} | max_mse_delta={s1.prune_mse_delta:.3e}"
    )
    print(f"  P5 Snapshot/Snap  : restore_max_diff={s1.restore_max_diff:.3e}")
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
