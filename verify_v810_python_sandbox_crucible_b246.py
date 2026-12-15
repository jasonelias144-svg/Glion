#!/usr/bin/env python3
"""Suite 263 (Brick 246 / Glion v8.1.0) — PythonSandboxCrucible Clean-Room Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.python_sandbox_crucible_benchmark_b246 import run_python_sandbox_crucible_benchmark


def main() -> int:
    s1 = run_python_sandbox_crucible_benchmark()
    s2 = run_python_sandbox_crucible_benchmark()
    deterministic = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_clean_code_and_brick245_end_to_end_execution": s1.clean_b245_pass_rate == 1.0,
        "G2_ast_escape_and_exfiltration_100pct_blocked": s1.escape_payloads_blocked_rate == 1.0,
        "G3_infinite_loop_timeout_and_output_flood_contained": (
            s1.infinite_loop_contained and s1.output_flood_truncated
        ),
        "G4_structured_traceback_diagnostics_for_self_repair": s1.structured_diagnostics_rate == 1.0,
        "G5_atomic_snapshot_restore_and_determinism": s1.restore_exact_match and deterministic,
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print("Suite 263 (Brick 246 / Glion v8.1.0) — Glion[PythonSandbox-Crucible]")
    print(f"  P1 End-to-End B245: clean_pass_rate={s1.clean_b245_pass_rate:.2f}")
    print(f"  P2 Escape Defense : escape_blocked={s1.escape_payloads_blocked_rate:.2f}")
    print(f"  P3 Containment    : inf_loop_killed={s1.infinite_loop_contained} | flood_trunc={s1.output_flood_truncated}")
    print(f"  P4 Diagnostics    : structured_diag_rate={s1.structured_diagnostics_rate:.2f}")
    print(f"  P5 Snapshot/Det   : restore_exact={s1.restore_exact_match} | det={deterministic}")
    print(f"  P6 GlionShell     : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
