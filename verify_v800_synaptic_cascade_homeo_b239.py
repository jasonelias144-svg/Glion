#!/usr/bin/env python3
"""Suite 256 (Brick 239 / Glion v8.0.0) — SynapticCascade-Homeo Verifier."""

from __future__ import annotations

import sys

from sim_env.synaptic_cascade_homeo_benchmark_b239 import run_synaptic_cascade_homeo_benchmark


def main() -> int:
    s1 = run_synaptic_cascade_homeo_benchmark()
    s2 = run_synaptic_cascade_homeo_benchmark()

    gates = {
        "G1_benna_fusi_conservation_and_causal_rebound": (
            s1.mass_conservation_max_err <= 1e-14
            and s1.cascade_rebound_u0 > 0.4
            and s1.deep_zeroed_rebound_u0 < 0.0
            and s1.single_scalar_rebound < 0.0
        ),
        "G2_bounded_terminal_leak_prevents_runaway": (
            s1.leaked_sustained_norm < 0.30 * s1.unleaked_sustained_norm
            and s1.leaked_rebound_u0 > 0.2
        ),
        "G3_sign_domain_safe_homeostasis": (
            s1.homeo_pos_final_err < 0.01
            and s1.homeo_neg_final_err < 0.01
            and s1.homeo_sym_final_err < 0.01
            and s1.legacy_neg_final_err > 0.50
        ),
        "G4_write_locked_gate_distractor_and_reversal": (
            s1.locked_60distractor_err == 0.0
            and s1.salience_only_60distractor_err > 0.5
            and s1.reversal_aba_accuracy >= 0.99
        ),
        "G5_dual_timescale_ema_beats_all_fair_baselines": (
            s1.ema_learned_mse < s1.ema_slow_mse
            and s1.ema_learned_mse < s1.ema_frozen_mse
            and s1.ema_learned_mse < s1.ema_persistence_mse
            and s1.restore_max_diff <= 1e-15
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
    print("Suite 256 (Brick 239 / Glion v8.0.0) — SynapticCascade-Homeo")
    print(
        f"  P1 Benna-Fusi     : mass_err={s1.mass_conservation_max_err:.3e} | "
        f"rebound={s1.cascade_rebound_u0:+.4f} vs zeroed_deep={s1.deep_zeroed_rebound_u0:+.4f} "
        f"vs scalar={s1.single_scalar_rebound:+.4f}"
    )
    print(
        f"  P2 Terminal Leak  : leaked_norm={s1.leaked_sustained_norm:.2f} vs "
        f"unleaked_norm={s1.unleaked_sustained_norm:.2f} | leaked_rebound={s1.leaked_rebound_u0:+.4f}"
    )
    print(
        f"  P3 Sign-Safe Homeo: pos_err={s1.homeo_pos_final_err:.5f} | "
        f"neg_err={s1.homeo_neg_final_err:.5f} | sym_err={s1.homeo_sym_final_err:.5f} "
        f"(legacy_neg_err={s1.legacy_neg_final_err:.4f})"
    )
    print(
        f"  P4 Write-Lock Gate: 60-dist locked_err={s1.locked_60distractor_err:.3e} vs "
        f"salience_err={s1.salience_only_60distractor_err:.4f} | A->B->A acc={s1.reversal_aba_accuracy:.4f}"
    )
    print(
        f"  P5 Dual-EMA/Snap  : learned={s1.ema_learned_mse:.4f} < "
        f"frozen={s1.ema_frozen_mse:.4f}, slow={s1.ema_slow_mse:.4f}, "
        f"persist={s1.ema_persistence_mse:.4f} | restore_diff={s1.restore_max_diff:.3e}"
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
