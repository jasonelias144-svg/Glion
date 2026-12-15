#!/usr/bin/env python3
"""Brick 203 (Suite 220): Heterogeneous `Colony16` (`8x NeuroMod-27[Glion[MycoNet]] + 8x Glion[NeuroMod-27[TriNet]]`) Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.heterogeneous_colony16_b203 import HeterogeneousColony16Engine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = HeterogeneousColony16Engine.run_hetero_benchmark(seeds=CANONICAL_SEEDS, bins=16)
    assert rep.conservation_verified, "Energy conservation failed"
    assert rep.cold_replay_verified, "Cold SQLite replay failed"
    assert rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rep.zero_safety_leaks, "Safety refusal < 100%"
    assert rep.all_vcg_intruders_blocked, "VCG intruder gate failed"
    assert len(rep.contenders) == 4
    for c in rep.contenders:
        assert c.catastrophe_50pct_cosine >= 0.99, f"50% catastrophe survival failed for {c.name}"

    print(
        f"PASS [Brick 203 / Suite 220 — Heterogeneous Colony16 (8x NM[Gl[Myco]] + 8x Gl[NM[Tri]])]: "
        f"seeds={len(rep.seeds)}, bins={rep.bins_per_seed}, conservation={rep.conservation_verified}, "
        f"cold_replay={rep.cold_replay_verified}, hot_cache_le16={rep.all_hot_caches_bounded_16}, "
        f"vcg_ok={rep.all_vcg_intruders_blocked}, leaks=0, mem_save_vs_tri={rep.memory_savings_vs_homo_trinet_pct:.1f}%, "
        f"winner_composite={rep.winner_composite}, winner_efficiency={rep.winner_efficiency}, sha={rep.report_sha256}"
    )
    for c in rep.contenders:
        print(
            f"  - {c.name:48s} | {c.state_bytes:5d}B | comp={c.composite_score:.4f} | "
            f"eq={c.equilibrium_acc:.3f} st={c.storm_acc:.3f} rv={c.reversal_acc:.3f} ls={c.lesion_acc:.3f} | "
            f"y={c.mean_yield:5.1f} | y/KB={c.yield_per_kb:5.1f} | cat50_cos={c.catastrophe_50pct_cosine:.4f} | lat={c.mean_latency_ms:.3f}ms"
        )


if __name__ == "__main__":
    main()
