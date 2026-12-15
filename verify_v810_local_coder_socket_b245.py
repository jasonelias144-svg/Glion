#!/usr/bin/env python3
"""Suite 262 (Brick 245 / Glion v8.1.0) — LocalCoderSocket Clean-Room Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.local_coder_socket_benchmark_b245 import run_local_coder_socket_benchmark


def main() -> int:
    s1 = run_local_coder_socket_benchmark()
    s2 = run_local_coder_socket_benchmark()
    deterministic = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_loopback_http_ollama_and_openai_wire_protocols": (
            s1.ollama_http_ast_rate == 1.0 and s1.openai_http_ast_rate == 1.0
        ),
        "G2_non_loopback_exfiltration_blocked": s1.remote_exfil_blocked_rate == 1.0,
        "G3_timeout_fallback_and_circuit_breaker": (
            s1.timeout_fallback_success_rate == 1.0 and s1.circuit_breaker_opened
        ),
        "G4_metabolic_budget_and_ast_extraction": (
            s1.budget_enforced and s1.noisy_extract_ok and s1.malformed_syntax_rejected
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and deterministic
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print("Suite 262 (Brick 245 / Glion v8.1.0) — Glion[LocalCoder-Socket]")
    print(f"  P1 Loopback HTTP : ollama_ast={s1.ollama_http_ast_rate:.2f} | openai_ast={s1.openai_http_ast_rate:.2f}")
    print(f"  P2 Host Security : remote_exfil_blocked={s1.remote_exfil_blocked_rate:.2f}")
    print(f"  P3 Resilience    : timeout_fallback={s1.timeout_fallback_success_rate:.2f} | circuit_open={s1.circuit_breaker_opened}")
    print(f"  P4 Budget & AST  : budget_enforced={s1.budget_enforced} | extract_ok={s1.noisy_extract_ok} | bad_rej={s1.malformed_syntax_rejected}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={deterministic}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
