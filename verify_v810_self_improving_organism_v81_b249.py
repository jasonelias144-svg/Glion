#!/usr/bin/env python3
"""Suite 266 (Brick 249 / Glion v8.1.0 Capstone) — SelfImprovingOrganism-v8.1 Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.self_improving_organism_v81_benchmark_b249 import (
    run_self_improving_organism_v81_benchmark,
)


def main() -> int:
    s1 = run_self_improving_organism_v81_benchmark()
    s2 = run_self_improving_organism_v81_benchmark()
    deterministic = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_live_http_coder_to_textbook_mastery": (
            s1.live_http_coder_ok and s1.textbook_mastery_rate == 1.0
        ),
        "G2_fork_verify_patch_and_hmac_signed_bundle": s1.signed_bundle_valid_rate == 1.0,
        "G3_human_gate_blocks_unapproved_and_tampered": (
            s1.unapproved_blocked_rate == 1.0 and s1.tamper_blocked_rate == 1.0
        ),
        "G4_approved_promotion_advances_vnext_and_ledger": (
            s1.post_promo_pass_rate == 1.0 and s1.ledger_chain_ok
        ),
        "G5_neuro_core_coupling_and_atomic_snapshot": (
            s1.neuro_core_coupled and s1.restore_exact_match and deterministic
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print("Suite 266 (Brick 249 / Glion v8.1.0 Capstone) — Glion[SelfImprovingOrganism-v8.1]")
    print(f"  P1 Coder+Textbook : live_http={s1.live_http_coder_ok} | mastery={s1.textbook_mastery_rate:.2f}")
    print(f"  P2 Signed Bundle  : valid_rate={s1.signed_bundle_valid_rate:.2f}")
    print(f"  P3 Human Gate     : unapproved_blocked={s1.unapproved_blocked_rate:.2f} | tamper_blocked={s1.tamper_blocked_rate:.2f}")
    print(f"  P4 v_next Promote : post_promo_pass={s1.post_promo_pass_rate:.2f} | ledger_chain_ok={s1.ledger_chain_ok}")
    print(f"  P5 Neuro+Snapshot : neuro_coupled={s1.neuro_core_coupled} | restore_exact={s1.restore_exact_match} | det={deterministic}")
    print(f"  P6 GlionShell     : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
