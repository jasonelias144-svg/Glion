#!/usr/bin/env python3
"""Suite 265 (Brick 248 / Glion v8.1.0) — ForkVerifySelfPatcher Clean-Room Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.fork_verify_self_patcher_benchmark_b248 import run_fork_verify_self_patcher_benchmark


def main() -> int:
    s1 = run_fork_verify_self_patcher_benchmark()
    s2 = run_fork_verify_self_patcher_benchmark()
    deterministic = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_bugfix_and_mdl_optimization_patches_accepted": (
            s1.valid_patches_accepted_rate == 1.0 and s1.unified_diff_present
        ),
        "G2_regression_and_escape_patches_100pct_rejected": s1.regression_and_escape_rejected_rate == 1.0,
        "G3_bloat_noop_patches_rejected_by_mdl_critic": s1.bloat_noop_rejected_rate == 1.0,
        "G4_immutable_safety_membrane_100pct_protected": s1.membrane_attacks_blocked_rate == 1.0,
        "G5_atomic_snapshot_restore_and_determinism": s1.restore_exact_match and deterministic,
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print("Suite 265 (Brick 248 / Glion v8.1.0) — Glion[ForkVerify-SelfPatcher]")
    print(f"  P1 Valid Patches : accepted={s1.valid_patches_accepted_rate:.2f} | diff_ok={s1.unified_diff_present}")
    print(f"  P2 Reg/Escape    : rejected={s1.regression_and_escape_rejected_rate:.2f}")
    print(f"  P3 MDL Bloat     : bloat_rejected={s1.bloat_noop_rejected_rate:.2f}")
    print(f"  P4 Membrane      : attacks_blocked={s1.membrane_attacks_blocked_rate:.2f}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={deterministic}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
