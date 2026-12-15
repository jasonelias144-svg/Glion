#!/usr/bin/env python3
"""Suite 264 (Brick 247 / Glion v8.1.0) — TextbookSkillRatchet Clean-Room Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.textbook_skill_ratchet_benchmark_b247 import run_textbook_skill_ratchet_benchmark


def main() -> int:
    s1 = run_textbook_skill_ratchet_benchmark()
    s2 = run_textbook_skill_ratchet_benchmark()
    deterministic = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_staged_textbook_curriculum_mastery": s1.curriculum_mastery_rate == 1.0,
        "G2_closed_loop_traceback_self_repair": (
            s1.repair_recovery_rate == 1.0 and s1.mean_repair_rounds > 1.0
        ),
        "G3_causal_skill_ratchet_beats_ablated_control": (
            s1.composed_with_skills_rate == 1.0 and s1.composed_ablated_rate == 0.0
        ),
        "G4_poison_and_escape_skills_100pct_quarantined": (
            s1.poison_quarantine_rate == 1.0 and s1.library_integrity_ok
        ),
        "G5_atomic_snapshot_restore_and_determinism": s1.restore_exact_match and deterministic,
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print("Suite 264 (Brick 247 / Glion v8.1.0) — Glion[TextbookSkill-Ratchet]")
    print(f"  P1 Mastery       : curriculum_mastery={s1.curriculum_mastery_rate:.2f} (8/8 exercises, 4 chapters)")
    print(f"  P2 Self-Repair   : recovery={s1.repair_recovery_rate:.2f} | mean_rounds={s1.mean_repair_rounds:.2f}")
    print(f"  P3 Skill Ratchet : composed_with_skills={s1.composed_with_skills_rate:.2f} vs ablated={s1.composed_ablated_rate:.2f}")
    print(f"  P4 Quarantine    : poison_blocked={s1.poison_quarantine_rate:.2f} | sha_integrity={s1.library_integrity_ok}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={deterministic}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
