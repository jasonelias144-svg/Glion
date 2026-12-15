#!/usr/bin/env python3
"""Suite 285 (Brick 268 / Glion v8.4.0) — Glion[DocForge-CodexWave2Blocks] Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.codex_wave2_blocks_benchmark_b268 import run_codex_wave2_blocks_benchmark


def main() -> int:
    s1 = run_codex_wave2_blocks_benchmark()
    s2 = run_codex_wave2_blocks_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_wave2_guild_builds_repairs_quarantines_four_new_blocks": (
            s1.wave2_blocks_registered == 4
            and s1.distinct_wave2_authors == 4
            and s1.repairs_recovered_total == 10
            and s1.saboteurs_blocked_total == 10
        ),
        "G2_cumulative_block_registry_tracks_block001_to_block008": (
            s1.total_cumulative_blocks == 8
            and s1.cumulative_registry_ok
            and len(s1.registry_sha256) == 16
        ),
        "G3_wave2_mdl_ast_compression_saves_nodes": (
            s1.mean_ast_saved >= 25.0
        ),
        "G4_eight_block_stack_beats_both_baseline_and_wave1_alone": (
            s1.all_wave2_blocks_positive
            and s1.full_8block_resilience >= 0.85
            and s1.wave2_marginal_lift >= 0.30
            and s1.total_lift_over_baseline >= 0.60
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

    print("Suite 285 (Brick 268 / Glion v8.4.0) — Glion[DocForge-CodexWave2Blocks]")
    print(
        f"  P1 Guild/Blocks  : total={s1.total_cumulative_blocks} (BLOCK-001..008) | wave2={s1.wave2_blocks_registered}/4 "
        f"| repairs={s1.repairs_recovered_total} | sab_blk={s1.saboteurs_blocked_total} | live_match={s1.live_wave2_anchors_matched}/4"
    )
    print(
        f"  P2 Registry/MDL  : reg_ok={s1.cumulative_registry_ok} | reg_sha={s1.registry_sha256} "
        f"| ast_saved=-{s1.mean_ast_saved:.1f}"
    )
    print(
        f"  P3 Synergy Lift  : base={s1.baseline_resilience:.4f} -> w1={s1.wave1_only_resilience:.4f} "
        f"-> full8={s1.full_8block_resilience:.4f} (w2=+{s1.wave2_marginal_lift:.4f}, tot=+{s1.total_lift_over_baseline:.4f})"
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
