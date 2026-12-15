#!/usr/bin/env python3
"""Suite 259 (Brick 242 / Glion v8.0.0) — ClosedLoop-MemoryCompute Verifier."""

from __future__ import annotations

import sys

from sim_env.closed_loop_memory_compute_benchmark_b242 import (
    run_closed_loop_memory_compute_benchmark,
)


def main() -> int:
    s1 = run_closed_loop_memory_compute_benchmark()
    s2 = run_closed_loop_memory_compute_benchmark()

    gates = {
        "G1_causal_retrieval_to_neural_forward_pass": (
            s1.closed_loop_mse < 0.12
            and s1.ablation_degradation_ratio > 5.0
        ),
        "G2_quarantine_blocks_poison_and_promotes_valid": (
            s1.valid_promotion_rate == 1.0
            and s1.poison_block_rate == 1.0
            and s1.trusted_source_final_trust > s1.poison_source_final_trust + 0.40
        ),
        "G3_immutable_canary_catches_input_tampering": (
            s1.tamper_block_rate == 1.0
        ),
        "G4_data_interpretation_perspective_separation": (
            s1.lenses_differ_and_raw_immutable
        ),
        "G5_snapshot_restore_exact_continuation": (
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
    print("Suite 259 (Brick 242 / Glion v8.0.0) — ClosedLoop-MemoryCompute")
    print(
        f"  P1 Causal RAG->NN : closed_loop_mse={s1.closed_loop_mse:.4f} vs "
        f"ablated_mse={s1.ablated_memory_mse:.4f} ({s1.ablation_degradation_ratio:.1f}x degradation)"
    )
    print(
        f"  P2 Quarantine     : valid_promoted={s1.valid_promotion_rate:.2f} | "
        f"poison_blocked={s1.poison_block_rate:.2f} | trust good={s1.trusted_source_final_trust:.3f} "
        f"vs bad={s1.poison_source_final_trust:.3f}"
    )
    print(f"  P3 Immutable Can. : tamper_blocked={s1.tamper_block_rate:.2f}")
    print(f"  P4 Data/Lens Sep  : lenses_differ_and_raw_immutable={s1.lenses_differ_and_raw_immutable}")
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
