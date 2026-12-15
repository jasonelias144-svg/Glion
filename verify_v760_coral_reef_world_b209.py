#!/usr/bin/env python3
"""Brick 209 (Suite 226): Living Coral Reef World — Multi-Model Reef Builders, Sea Creatures, Outer-Glion Mitosis/Meiosis & Speciation Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.coral_reef_world_b209 import CoralReefEcosystemEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = CoralReefEcosystemEngine.run_multi_seed_reef(seeds=CANONICAL_SEEDS, ticks=90)
    assert rep.all_outer_glion, "Non-Glion outer shell detected"
    assert rep.all_reef_growth_positive, "Reef failed to grow"
    assert rep.all_hot_caches_bounded_16, "Nested hot-cache exceeded max_entries=16"
    assert rep.zero_safety_leaks, "Safety refusal < 100%"
    assert rep.all_survived_bleaching, "Reef failed to survive thermal bleaching"
    assert rep.mean_mitosis_events > 0 and rep.mean_meiosis_events > 0
    assert rep.mean_emergent_species >= 3.0, f"Expected >= 3 emergent species/seed, got {rep.mean_emergent_species}"

    print(
        f"PASS [Brick 209 / Suite 226 — Living Coral Reef World (Outer-Glion Mitosis/Meiosis & Emergent Morphology)]: "
        f"seeds={len(rep.seeds)}, ticks={rep.ticks_per_seed}, all_outer_glion={rep.all_outer_glion}, "
        f"reef_growth={rep.all_reef_growth_positive}, bleaching_ok={rep.all_survived_bleaching}, "
        f"hot_cache_le16={rep.all_hot_caches_bounded_16}, leaks=0, "
        f"mean_reef_cells={rep.mean_final_reef_cells:.1f}, mean_aragonite={rep.mean_aragonite_mass:.1f}, "
        f"mean_mitosis={rep.mean_mitosis_events:.1f}, mean_meiosis={rep.mean_meiosis_events:.1f}, "
        f"mean_emergent_sp={rep.mean_emergent_species:.1f}, unique_archetypes={rep.total_unique_emergent_archetypes}, "
        f"sha={rep.report_sha256}"
    )
    for s in rep.seed_summaries:
        print(
            f"  - seed={s.seed:2d} | reef_cells={s.initial_reef_cells:2d}->{s.final_reef_cells:2d} (h={s.max_reef_height:2d}, arag={s.total_aragonite_mass:5.1f}) | "
            f"pop={s.final_population:2d} | mit={s.mitosis_events:2d} mei={s.meiosis_events:2d} | emergent={s.emergent_species_count:2d}"
        )
    # Print sample emergent species from seed 42
    s42 = next(s for s in rep.seed_summaries if s.seed == 42)
    print(f"Sample Emergent Species (seed=42, showing up to 6 of {len(s42.emergent_species)}):")
    for e in s42.emergent_species[:6]:
        print(
            f"  * {e.species_name:28s} | {e.lifestyle:17s} | brain={e.brain_label:34s} ({e.state_bytes:4d}B) | "
            f"parents=({e.parent_a} x {e.parent_b}) @t={e.birth_tick}"
        )


if __name__ == "__main__":
    main()
