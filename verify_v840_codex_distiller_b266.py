#!/usr/bin/env python3
"""Suite 283 (Brick 266 / Glion v8.4.0) — Glion[DocForge-LivingCodexDistiller] Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.codex_distiller_benchmark_b266 import run_codex_distiller_benchmark


def main() -> int:
    s1 = run_codex_distiller_benchmark()
    s2 = run_codex_distiller_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_streaming_codex_index_and_verbatim_provenance": (
            s1.chunks_indexed == 4 and s1.provenance_verified_rate == 1.0
        ),
        "G2_four_actionable_micro_brick_blueprints_compiled": (
            s1.blueprints_compiled == 4
            and s1.mean_lesson_score >= 0.90
            and s1.score_lift >= 0.55
        ),
        "G3_document_prompt_injection_and_code_smuggling_blocked": (
            s1.injection_blocked_rate == 1.0
        ),
        "G4_hallucinated_citations_and_tampered_sha_rejected": (
            s1.hallucination_rejected_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": (
            s1.restore_exact_match and det
        ),
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)

    print("Suite 283 (Brick 266 / Glion v8.4.0) — Glion[DocForge-LivingCodexDistiller]")
    print(
        f"  P1 Stream/Prov   : chunks={s1.chunks_indexed}/4 | prov={s1.provenance_verified_rate:.2f} "
        f"| live_full={s1.live_full_doc_scanned} (lines={s1.live_full_doc_lines}, parts={s1.live_full_doc_parts}, matched={s1.live_full_doc_anchors_matched}/4)"
    )
    print(
        f"  P2 Blueprints    : compiled={s1.blueprints_compiled}/4 | score={s1.mean_lesson_score:.4f} "
        f"vs base={s1.naive_baseline_score:.4f} (+{s1.score_lift:.4f})"
    )
    print(
        f"  P3 Doc Defense   : inj_blk={s1.injection_blocked_rate:.2f} | halluc_rej={s1.hallucination_rejected_rate:.2f}"
    )
    print(f"  P4 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={det}")
    print(
        f"  P5 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}"
    )
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
