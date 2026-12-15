#!/usr/bin/env python3
"""Suite 255 (Brick 238 / Glion v8.0.0 Opener) — NeuroSeed-Core Verifier."""

from __future__ import annotations

import sys

from sim_env.neuroseed_core_benchmark_b238 import run_neuroseed_core_benchmark


def main() -> int:
    s1 = run_neuroseed_core_benchmark()
    s2 = run_neuroseed_core_benchmark()

    gates = {
        "G1_exact_zero_perturbation_mitosis": s1.zero_eps_max_diff <= 1e-15,
        "G2_symmetry_breaking_and_differentiation": (
            s1.symbreak_init_max_diff < 0.02
            and s1.daughter_l2_separation > 0.25
            and s1.mitotic_final_mse < 0.5 * s1.unsplit_final_mse
        ),
        "G3_consumed_plasticity_and_freeze_contract": (
            s1.frozen_weight_delta == 0.0
            and s1.aged_weight_delta < s1.young_weight_delta
            and s1.frozen_parent_daughter_delta > 0.0
        ),
        "G4_exact_training_continuation_snapshot_restore": (
            s1.restore_continuation_max_diff <= 1e-15
            and s1.restore_mode_preserved
            and s1.fork_parent_max_diff == 0.0
        ),
        "G5_moment_continuity_preserves_post_birth_stability": (
            s1.moment_preserved_post_mse <= s1.moment_zeroed_post_mse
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
    print("Suite 255 (Brick 238 / Glion v8.0.0) — NeuroSeed-Core")
    print(f"  P1 Zero-Eps Mitosis: max_abs_diff={s1.zero_eps_max_diff:.3e}")
    print(
        f"  P2 Sym-Break Mitosis: init_drift={s1.symbreak_init_max_diff:.5f} | "
        f"mitotic_mse={s1.mitotic_final_mse:.4f} vs unsplit_mse={s1.unsplit_final_mse:.4f} | "
        f"daughter_L2={s1.daughter_l2_separation:.4f}"
    )
    print(
        f"  P3 Consumed Plasticity: frozen_dW={s1.frozen_weight_delta:.3e} | "
        f"aged_dW={s1.aged_weight_delta:.4f} < young_dW={s1.young_weight_delta:.4f} | "
        f"daughter_of_frozen_dW={s1.frozen_parent_daughter_delta:.4f}"
    )
    print(
        f"  P4 Continuation/Fork: restore_diff={s1.restore_continuation_max_diff:.3e} "
        f"(mode_ok={s1.restore_mode_preserved}) | fork_parent_diff={s1.fork_parent_max_diff:.3e}"
    )
    print(
        f"  P5 Moment Continuity: preserved_mse={s1.moment_preserved_post_mse:.4f} "
        f"vs zeroed_mse={s1.moment_zeroed_post_mse:.4f}"
    )
    print(
        f"  P6 GlionShell/Safety: bytes={s1.state_bytes} safe={s1.glion_safe} "
        f"hot16={s1.hot_cache_le16}"
    )
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
