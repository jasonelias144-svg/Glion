#!/usr/bin/env python3
"""Suite 269 (Brick 252 / Glion v8.2.0) — GeoPoint & LivingLine Clean-Room Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.geopoint_living_line_benchmark_b252 import run_geopoint_living_line_benchmark


def main() -> int:
    s1 = run_geopoint_living_line_benchmark()
    s2 = run_geopoint_living_line_benchmark()
    deterministic = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_connected_glion_network_beats_isolated_points": (
            s1.connection_speedup_ratio >= 5.0 and s1.connected_consensus_mse < s1.isolated_consensus_mse
        ),
        "G2_living_line_dynamics_and_pruning": (
            s1.max_line_multiplicity >= 2 and s1.distinct_line_colors >= 2 and s1.mean_lines_pruned >= 1.0
        ),
        "G3_overseer_on_demand_3d_glion_spawning": (
            s1.coverage_after_spawn > s1.coverage_before_spawn + 0.20
        ),
        "G4_byzantine_rogue_point_quarantine": s1.rogue_quarantine_rate == 1.0,
        "G5_atomic_snapshot_restore_and_determinism": s1.restore_exact_match and deterministic,
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print("Suite 269 (Brick 252 / Glion v8.2.0) — Glion[GeoPoint-LivingLine]")
    print(
        f"  P1 Info Sharing : connected_mse={s1.connected_consensus_mse:.4f} vs "
        f"isolated_mse={s1.isolated_consensus_mse:.4f} ({s1.connection_speedup_ratio:.1f}x better)"
    )
    print(
        f"  P2 LivingLines  : max_mult={s1.max_line_multiplicity} | colors={s1.distinct_line_colors} | "
        f"mean_pruned={s1.mean_lines_pruned:.1f}"
    )
    print(f"  P3 Overseer 3D  : octant_cov={s1.coverage_before_spawn:.2f} -> {s1.coverage_after_spawn:.2f}")
    print(f"  P4 Quarantine   : rogue_quarantine={s1.rogue_quarantine_rate:.2f}")
    print(f"  P5 Snapshot/Det : restore_exact={s1.restore_exact_match} | det={deterministic}")
    print(f"  P6 GlionShell   : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
