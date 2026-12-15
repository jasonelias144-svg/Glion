#!/usr/bin/env python3
"""Brick 210 (Suite 227): Wayfarer `coral-reef-world@1` — Trophic Self-Sustaining Reef, World Administrator & Avatar Protocol Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS
from sim_env.wayfarer_coral_reef_admin_b210 import WayfarerCoralReefAdminEngine


def main() -> None:
    rep = WayfarerCoralReefAdminEngine.run_admin_reef_benchmark(seeds=CANONICAL_SEEDS, ticks=80)
    assert rep.all_outer_glion, "Non-Glion outer shell detected"
    assert rep.all_cold_replay_ok, "Cold SQLite replay failed"
    assert rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rep.zero_safety_leaks, "Safety refusal < 100%"
    assert rep.resume_bit_identical, "Idempotent WAL resume failed"
    assert rep.mean_self_sustaining_score >= 0.90, f"Expected >= 0.90 sustainability, got {rep.mean_self_sustaining_score}"

    print(
        f"PASS [Brick 210 / Suite 227 — Wayfarer coral-reef-world@1 (World Admin + Trophic Ecology + Avatars)]: "
        f"seeds={len(rep.seeds)}, ticks={rep.ticks_per_seed}, admin={rep.admin_model} ({rep.admin_state_bytes}B), "
        f"outer_glion=True, cold_replay=True, resume_ok={rep.resume_bit_identical}, hot_cache_le16=True, leaks=0, "
        f"sustain={rep.mean_self_sustaining_score:.4f}, mean_reef={rep.mean_reef_cells:.1f}, "
        f"mean_meiosis={rep.mean_meiosis_events:.1f}, mean_emergent={rep.mean_emergent_species:.1f}, sha={rep.report_sha256}"
    )
    for s in rep.seed_summaries:
        print(
            f"  - seed={s.seed:2d} | reef={s.final_reef_cells:3d} (arag={s.final_aragonite_mass:5.1f}) | "
            f"pop={s.final_population:2d} (roles={s.trophic_roles_present}) | mit={s.mitosis_total:2d} mei={s.meiosis_total:2d} pred={s.predation_events:2d} | "
            f"intro={s.species_introductions} (avatar={s.avatar_introductions}) | emergent={s.emergent_species_count:2d} | "
            f"sustain={s.self_sustaining_score:.4f} | admin_lat={s.mean_admin_latency_ms:.3f}ms"
        )


if __name__ == "__main__":
    main()
