#!/usr/bin/env python3
"""Suite 284 (Brick 267 / Glion v8.4.0) — Glion[DocForge-CodexBlocksGuild] Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.codex_blocks_guild_benchmark_b267 import run_codex_blocks_guild_benchmark


def main() -> int:
    s1 = run_codex_blocks_guild_benchmark()
    s2 = run_codex_blocks_guild_benchmark()
    det = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_guild_builds_repairs_quarantines_four_codex_blocks": (
            s1.blocks_registered == 4
            and s1.distinct_authors == 4
            and s1.repairs_recovered_total == 10
            and s1.saboteurs_blocked_total == 10
        ),
        "G2_cumulative_block_registry_tracks_block001_to_block004_with_origin": (
            s1.registry_provenance_ok and len(s1.registry_sha256) == 16
        ),
        "G3_mdl_ast_compression_saves_nodes_across_codex_blocks": (
            s1.mean_ast_saved >= 25.0
        ),
        "G4_live_biosphere_harmony_lift_from_all_four_codex_blocks": (
            s1.all_four_blocks_positive_lift
            and s1.codex_harmony_index >= 0.85
            and s1.harmony_lift >= 0.55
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

    print("Suite 284 (Brick 267 / Glion v8.4.0) — Glion[DocForge-CodexBlocksGuild]")
    print(
        f"  P1 Guild/Blocks  : blocks={s1.blocks_registered}/4 (BLOCK-001..004) | authors={s1.distinct_authors}/4 "
        f"| repairs={s1.repairs_recovered_total} | sab_blk={s1.saboteurs_blocked_total}"
    )
    print(
        f"  P2 Registry/MDL  : prov_ok={s1.registry_provenance_ok} | reg_sha={s1.registry_sha256} "
        f"| ast_saved=-{s1.mean_ast_saved:.1f}"
    )
    print(
        f"  P3 Live Lift     : harmony={s1.baseline_harmony_index:.4f} -> {s1.codex_harmony_index:.4f} "
        f"(+{s1.harmony_lift:.4f}) | all_pos={s1.all_four_blocks_positive_lift}"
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
