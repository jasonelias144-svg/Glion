"""Verification Suite 60: Brick 41 — Subconscious Sleep Consolidation & Archetype Compression."""

from __future__ import annotations

from inner_theater import MemoryEngram, SubconsciousSleepConsolidator
from sim_env.deliberative_open_world_runner import DeliberativeOpenWorldRunner


def main() -> None:
    runner = DeliberativeOpenWorldRunner(seed=42)

    # 1. Solve 12 open-ended levels (3 raw engrams per domain across 4 domains = 12 engrams)
    rep1 = runner.run_deliberative_climb(levels=12)
    assert rep1.levels_solved == 12
    assert runner.lake.engram_count == 12

    # Inject 4 stale low-salience, low-prior noise engrams to test synaptic pruning
    for i in range(1, 5):
        eid = f"engram_stale_noise_{i}"
        runner.lake.store_engram(
            MemoryEngram(eid, f"stale distraction {i}", ("noise", f"trivia_{i}"), ("junk",), salience=0.25)
        )
        runner.intuition._significance_prior[eid] = 0.20
    assert runner.lake.engram_count == 16

    # 2. Run biological sleep consolidation: prune noise + compress clusters into 4 Archetype Engrams
    sleep_rep = SubconsciousSleepConsolidator.consolidate(
        runner.lake,
        runner.intuition,
        prune_threshold=0.48,
        cluster_min_size=3,
    )
    assert sleep_rep.engrams_before == 16
    assert len(sleep_rep.pruned_ids) == 4, f"Expected 4 pruned distractors, got {sleep_rep.pruned_ids}"
    assert sleep_rep.raw_engrams_compressed == 12
    assert len(sleep_rep.archetypes_created) == 4
    assert sleep_rep.engrams_after == 4
    assert sleep_rep.compression_ratio_pct == 75.0

    # Reset domain tail pointers to the new archetypes so post-sleep engrams link cleanly
    for dom in ("math", "code", "planning", "synth_math_x_code"):
        runner._domain_last_engram[dom] = f"archetype_{dom}"

    # 3. Wake up and solve L13..L16 — verify zero forgetting and 4/4 intuition-guided efficiency!
    rep2 = runner.run_deliberative_climb(levels=4)
    assert rep2.levels_solved == 4
    assert [r.level for r in rep2.records] == [13, 14, 15, 16]
    assert rep2.intuition_guided_levels == 4, (
        f"Expected 4/4 post-sleep intuition-guided solves from archetypes, got {rep2.intuition_guided_levels}"
    )
    assert rep2.late_mean_cost_ratio <= 0.725
    assert rep2.external_monologue_leaks == 0
    assert rep2.conscious_queries_issued == 0

    print(
        f"[PASS] Glion Subconscious Sleep Consolidation (Brick 41): "
        f"lake={sleep_rep.engrams_before}->{sleep_rep.engrams_after} ({sleep_rep.compression_ratio_pct:.1f}% compressed) | "
        f"pruned={len(sleep_rep.pruned_ids)} archetypes={len(sleep_rep.archetypes_created)} | "
        f"post_sleep=L13..L16 (intuition_guided=4/4, cost_ratio={rep2.late_mean_cost_ratio:.2f})"
    )
    print("All Glion Subconscious Sleep Consolidation checks passed.")


if __name__ == "__main__":
    main()
