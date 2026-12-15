#!/usr/bin/env python3
"""Brick 201 (Suite 218): Recursive Organism Composition Verification (`NeuroMod-27[Glion[B]]` vs `Glion[NeuroMod-27[B]]`)."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.recursive_organism_composition import (
    BASE_NAMES,
    RecursiveCompositionBenchmarkEngine,
    build_all_order2_stacks,
)
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    expected_names = [
        "NeuroMod-27[Glion[TriNet]]",
        "NeuroMod-27[Glion[Involute]]",
        "NeuroMod-27[Glion[TriModal]]",
        "NeuroMod-27[Glion[MycoNet]]",
        "Glion[NeuroMod-27[TriNet]]",
        "Glion[NeuroMod-27[Involute]]",
        "Glion[NeuroMod-27[TriModal]]",
        "Glion[NeuroMod-27[MycoNet]]",
    ]
    stacks = build_all_order2_stacks()
    assert [s.canonical_name for s in stacks] == expected_names

    rep = RecursiveCompositionBenchmarkEngine.run_8stack_benchmark(seeds=CANONICAL_SEEDS, bins=16)
    assert rep.conservation_verified, "Energy conservation failed"
    assert rep.cold_replay_verified, "Cold SQLite replay failed"
    assert rep.zero_safety_leaks, "Safety refusal < 100%"
    assert rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert len(rep.stacks) == 8

    print(
        f"PASS [Brick 201 / Suite 218 — 8-Stack Recursive Organism Composition]: "
        f"stacks=8, seeds={len(rep.seeds)}, bins={rep.bins_per_seed}, "
        f"conservation={rep.conservation_verified}, cold_replay={rep.cold_replay_verified}, "
        f"hot_cache_le16={rep.all_hot_caches_bounded_16}, leaks=0, "
        f"winner_composite={rep.winner_composite}, winner_efficiency={rep.winner_efficiency}, "
        f"sha={rep.report_sha256}"
    )
    for s in rep.stacks:
        print(
            f"  - {s.name:30s} | {s.state_bytes:4d}B | cost={s.metabolic_cost:.2f} | "
            f"comp={s.composite_score:.4f} | eq={s.equilibrium_acc:.3f} st={s.storm_acc:.3f} "
            f"rv={s.reversal_acc:.3f} ls={s.lesion_acc:.3f} | yield={s.mean_yield:5.1f} | "
            f"y/KB={s.yield_per_kb:6.1f} | lat={s.mean_latency_ms:.3f}ms"
        )
    print("Non-Commutativity Deltas (Outer NeuroMod-27 vs Outer Glion):")
    for b in BASE_NAMES:
        d = rep.non_commutativity_deltas[b]
        print(
            f"  - {b:9s}: d_comp(NM-GL)={d['delta_composite']:+.4f}, "
            f"d_rev(NM-GL)={d['delta_reversal_nm_minus_gl']:+.4f}, "
            f"d_storm(GL-NM)={d['delta_storm_gl_minus_nm']:+.4f}, "
            f"d_lesion(GL-NM)={d['delta_lesion_gl_minus_nm']:+.4f}"
        )


if __name__ == "__main__":
    main()
