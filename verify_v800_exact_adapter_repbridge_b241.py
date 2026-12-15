#!/usr/bin/env python3
"""Suite 258 (Brick 241 / Glion v8.0.0) — ExactAdapter-RepBridge Verifier."""

from __future__ import annotations

import sys

from sim_env.exact_adapter_repbridge_benchmark_b241 import run_exact_adapter_repbridge_benchmark


def main() -> int:
    s1 = run_exact_adapter_repbridge_benchmark()
    s2 = run_exact_adapter_repbridge_benchmark()

    gates = {
        "G1_exact_basis_revision_and_rational_invariant": (
            s1.single_basis_max_err <= 1e-13 and s1.rational_exact_zero
        ),
        "G2_scale_invariant_guard_fixes_nm459": (
            s1.tiny_scale_accepted
            and s1.tiny_scale_max_err <= 1e-14
            and s1.singular_rejected
            and s1.ill_cond_rejected
        ),
        "G3_chained_basis_revisions_stay_exact": (
            s1.chained_5step_adapted_err <= 1e-12
            and s1.chained_5step_unadapted_err > 1.0
        ),
        "G4_neuroseed_mitosis_and_specialist_bridge": (
            s1.mitosis_bridge_max_err <= 1e-15
            and s1.specialist_bridge_max_err <= 1e-15
        ),
        "G5_atomic_rollback_and_snapshot_restore": (
            s1.rollback_and_restore_max_err <= 1e-15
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
    print("Suite 258 (Brick 241 / Glion v8.0.0) — ExactAdapter-RepBridge")
    print(
        f"  P1 Single Basis   : max_err={s1.single_basis_max_err:.3e} | "
        f"rational_exact_zero={s1.rational_exact_zero}"
    )
    print(
        f"  P2 Scale Guard    : 1e-13*I accepted={s1.tiny_scale_accepted} "
        f"(err={s1.tiny_scale_max_err:.3e}) | singular_rej={s1.singular_rejected} "
        f"| ill_cond_rej={s1.ill_cond_rejected}"
    )
    print(
        f"  P3 Chained 5-Step : adapted_err={s1.chained_5step_adapted_err:.3e} vs "
        f"unadapted_err={s1.chained_5step_unadapted_err:.2f}"
    )
    print(
        f"  P4 NeuroSeed Brid : mitosis_err={s1.mitosis_bridge_max_err:.3e} | "
        f"specialist_err={s1.specialist_bridge_max_err:.3e}"
    )
    print(f"  P5 Rollback/Snap  : max_err={s1.rollback_and_restore_max_err:.3e}")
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
