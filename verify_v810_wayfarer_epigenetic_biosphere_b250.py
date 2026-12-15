#!/usr/bin/env python3
"""Suite 267 (Brick 250 / Glion v8.1.0) — WayfarerEpigeneticBiosphere Clean-Room Verifier."""

from __future__ import annotations

import pathlib
import sys

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.wayfarer_epigenetic_biosphere_benchmark_b250 import (
    run_wayfarer_epigenetic_biosphere_benchmark,
)


def main() -> int:
    s1 = run_wayfarer_epigenetic_biosphere_benchmark()
    s2 = run_wayfarer_epigenetic_biosphere_benchmark()
    deterministic = s1.result_sha256 == s2.result_sha256

    gates = {
        "G1_dual_evolution_beats_germline_and_epigenetic_only": (
            s1.dual_mean_fitness > s1.germline_only_mean_fitness + 0.15
            and s1.dual_mean_fitness > s1.epigenetic_only_mean_fitness
        ),
        "G2_within_lifetime_epigenetic_policies_crucible_verified": (
            s1.epigenetic_crucible_pass_rate == 1.0
        ),
        "G3_transgenerational_inheritance_and_mycelial_transfer": (
            s1.inherited_headstart_gain > 0.15 and s1.mean_mycelial_transfers >= 10.0
        ),
        "G4_rogue_mutagens_and_membrane_tamper_100pct_blocked": (
            s1.rogue_mutagen_blocked_rate == 1.0
        ),
        "G5_atomic_snapshot_restore_and_determinism": s1.restore_exact_match and deterministic,
        "G6_glion_shell_safety_cache_and_bounds": (
            s1.glion_safe and s1.hot_cache_le16 and s1.state_bytes <= 1024
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    print("Suite 267 (Brick 250 / Glion v8.1.0) — Glion[WayfarerEpigenetic-Biosphere]")
    print(
        f"  P1 Evolution     : Dual={s1.dual_mean_fitness:.4f} > "
        f"EpiOnly={s1.epigenetic_only_mean_fitness:.4f} > GermlineOnly={s1.germline_only_mean_fitness:.4f}"
    )
    print(f"  P2 Crucible Epi  : crucible_pass_rate={s1.epigenetic_crucible_pass_rate:.2f}")
    print(f"  P3 Inherit/Myco  : headstart_gain=+{s1.inherited_headstart_gain:.4f} | mean_myco_tx={s1.mean_mycelial_transfers:.1f}")
    print(f"  P4 Rogue Defense : mutagen_blocked={s1.rogue_mutagen_blocked_rate:.2f}")
    print(f"  P5 Snapshot/Det  : restore_exact={s1.restore_exact_match} | det={deterministic}")
    print(f"  P6 GlionShell    : bytes={s1.state_bytes} safe={s1.glion_safe} hot16={s1.hot_cache_le16}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: {passed}/{total} gates passed | sha={s1.result_sha256}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
