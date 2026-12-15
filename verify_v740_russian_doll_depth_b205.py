#!/usr/bin/env python3
"""Brick 205 (Suite 222): Homogeneous Russian-Doll Depth (`k-Glion[MycoNet]` & `k-NeuroMod[MycoNet]`, k=1..4) Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.russian_doll_depth_b205 import RussianDollDepthEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = RussianDollDepthEngine.run_depth_benchmark(seeds=CANONICAL_SEEDS, bins=16)
    assert rep.conservation_verified, "Energy conservation failed"
    assert rep.cold_replay_verified, "Cold SQLite replay failed"
    assert rep.all_hot_caches_bounded_16, "Nested hot-cache exceeded max_entries=16"
    assert rep.zero_safety_leaks, "Safety refusal < 100%"
    assert len(rep.contenders) == 8
    for c in rep.contenders:
        assert c.nested_shell_count == c.depth_k, f"Shell count mismatch on {c.label}"

    print(
        f"PASS [Brick 205 / Suite 222 — Russian-Doll Depth Scaling (k-Glion & k-NeuroMod, k=1..4)]: "
        f"seeds={len(rep.seeds)}, bins={rep.bins_per_seed}, conservation={rep.conservation_verified}, "
        f"cold_replay={rep.cold_replay_verified}, hot_cache_le16={rep.all_hot_caches_bounded_16}, leaks=0, "
        f"best_glion={rep.best_glion_depth}, best_neuromod={rep.best_neuromod_depth}, "
        f"winner_composite={rep.winner_composite}, winner_efficiency={rep.winner_efficiency}, sha={rep.report_sha256}"
    )
    for c in rep.contenders:
        print(
            f"  - {c.label:22s} | {c.state_bytes:3d}B | comp={c.composite_score:.4f} (dK={c.delta_comp_vs_prev_k:+.4f}) | "
            f"eq={c.equilibrium_acc:.3f} st={c.storm_acc:.3f} rv={c.reversal_acc:.3f} ls={c.lesion_acc:.3f} | "
            f"y={c.mean_yield:5.1f} | y/KB={c.yield_per_kb:6.1f} | lat={c.mean_latency_ms:.3f}ms"
        )


if __name__ == "__main__":
    main()
