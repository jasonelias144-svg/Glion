#!/usr/bin/env python3
"""Brick 202 (Suite 219): Vertical Depth (Order-3) vs. Horizontal Colony Scaling (`Colony16[Order-2]`) Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.depth_vs_colony_scaling_b202 import DepthVsColonyScalingEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = DepthVsColonyScalingEngine.run_scaling_benchmark(seeds=CANONICAL_SEEDS, bins=16)
    assert rep.conservation_verified, "Energy conservation failed"
    assert rep.cold_replay_verified, "Cold SQLite replay failed"
    assert rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rep.zero_safety_leaks, "Safety refusal < 100%"
    assert len(rep.contenders) == 6
    assert rep.winner_composite.startswith("Colony16["), f"Expected Colony16 composite win, got {rep.winner_composite}"

    print(
        f"PASS [Brick 202 / Suite 219 — Vertical Depth (Order-3) vs Horizontal Colony16 Scaling]: "
        f"seeds={len(rep.seeds)}, bins={rep.bins_per_seed}, conservation={rep.conservation_verified}, "
        f"cold_replay={rep.cold_replay_verified}, hot_cache_le16={rep.all_hot_caches_bounded_16}, leaks=0, "
        f"winner_composite={rep.winner_composite}, winner_efficiency={rep.winner_efficiency}, "
        f"winner_catastrophe={rep.winner_catastrophe}, sha={rep.report_sha256}"
    )
    for c in rep.contenders:
        print(
            f"  - {c.name:40s} | {c.state_bytes:4d}B | comp={c.composite_score:.4f} | "
            f"eq={c.equilibrium_acc:.3f} st={c.storm_acc:.3f} rv={c.reversal_acc:.3f} ls={c.lesion_acc:.3f} | "
            f"y={c.mean_yield:5.1f} | y/KB={c.yield_per_kb:6.1f} | cat50_cos={c.catastrophe_50pct_cosine:.4f} | lat={c.mean_latency_ms:.3f}ms"
        )


if __name__ == "__main__":
    main()
