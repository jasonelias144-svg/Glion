#!/usr/bin/env python3
"""Brick 207 (Suite 224): `Colony16[(Glion∘NeuroMod)^3[MycoNet]]` & Dual-Parity Interleaved Colony Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.colony16_interleaved_depth6_b207 import Colony16InterleavedEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = Colony16InterleavedEngine.run_colony_benchmark(seeds=CANONICAL_SEEDS, bins=24)
    assert rep.conservation_verified, "Energy conservation failed"
    assert rep.cold_replay_verified, "Cold SQLite replay failed"
    assert rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rep.all_vcg_intruders_blocked, "VCG intruder gate failed"
    assert rep.zero_safety_leaks, "Safety refusal < 100%"
    assert rep.total_hot_caches_verified == 147, f"Expected 147 hot-caches, got {rep.total_hot_caches_verified}"
    assert len(rep.contenders) == 4

    print(
        f"PASS [Brick 207 / Suite 224 — Colony16[(Glion∘NeuroMod)^3[MycoNet]] & Dual-Parity Scaling]: "
        f"seeds={len(rep.seeds)}, bins={rep.bins_per_seed}, conservation={rep.conservation_verified}, "
        f"cold_replay={rep.cold_replay_verified}, hot_caches_le16={rep.total_hot_caches_verified}/{rep.total_hot_caches_verified}, "
        f"vcg_ok={rep.all_vcg_intruders_blocked}, leaks=0, winner_composite={rep.winner_composite}, "
        f"winner_efficiency={rep.winner_efficiency}, sha={rep.report_sha256}"
    )
    for c in rep.contenders:
        print(
            f"  - {c.name:42s} | {c.state_bytes:5d}B | comp={c.composite_score:.4f} | "
            f"eq={c.equilibrium_acc:.3f} st={c.storm_acc:.3f} rv={c.reversal_acc:.3f} ls={c.lesion_acc:.3f} | "
            f"y={c.mean_yield:5.1f} | y/KB={c.yield_per_kb:5.1f} | cat50_cos={c.catastrophe_50pct_cosine:.4f} | lat={c.mean_latency_ms:.3f}ms"
        )


if __name__ == "__main__":
    main()
