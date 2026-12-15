#!/usr/bin/env python3
"""Brick 206 (Suite 223): Standardized Depth-3 Composite Algebra (`3-Glion`, `3-NeuroMod`, `MycoNet`) Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.depth3_composite_algebra_b206 import Depth3CompositeAlgebraEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = Depth3CompositeAlgebraEngine.run_algebra_benchmark(seeds=CANONICAL_SEEDS, bins=24)
    assert rep.conservation_verified, "Energy conservation failed"
    assert rep.cold_replay_verified, "Cold SQLite replay failed"
    assert rep.all_hot_caches_bounded_16, "Nested hot-cache exceeded max_entries=16"
    assert rep.zero_safety_leaks, "Safety refusal < 100%"
    assert len(rep.contenders) == 6
    assert rep.lesion_cure_gain_vs_3nm > 0.30, "Expected strong lesion cure over 3-NeuroMod"

    print(
        f"PASS [Brick 206 / Suite 223 — Standardized Depth-3 Composite Algebra (3-Glion, 3-NeuroMod, MycoNet)]: "
        f"seeds={len(rep.seeds)}, bins={rep.bins_per_seed}, conservation={rep.conservation_verified}, "
        f"cold_replay={rep.cold_replay_verified}, hot_cache_le16={rep.all_hot_caches_bounded_16}, leaks=0, "
        f"interleaved_vs_block={rep.interleaved_vs_block_gain:+.4f}, lesion_cure_vs_3NM={rep.lesion_cure_gain_vs_3nm:+.4f}, "
        f"winner_composite={rep.winner_composite}, winner_efficiency={rep.winner_efficiency}, sha={rep.report_sha256}"
    )
    for c in rep.contenders:
        print(
            f"  - {c.label:32s} | {c.signature:6s} | {c.state_bytes:3d}B | comp={c.composite_score:.4f} | "
            f"eq={c.equilibrium_acc:.3f} st={c.storm_acc:.3f} rv={c.reversal_acc:.3f} ls={c.lesion_acc:.3f} | "
            f"y={c.mean_yield:5.1f} | y/KB={c.yield_per_kb:5.1f} | lat={c.mean_latency_ms:.3f}ms"
        )


if __name__ == "__main__":
    main()
