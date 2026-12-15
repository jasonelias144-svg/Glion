"""Verification Suite 109: Brick 91 — Jigsaw Worldview Engine, Abyssal Reef World & Nautilus-Manta Avatar."""

from __future__ import annotations

from model_avatar import WorldviewPuzzleEngine


def main() -> None:
    rep = WorldviewPuzzleEngine().run_worldview_discovery()

    for row in rep.step_rows:
        if row["step"] in (1, 3, 6, 10, 13, 16) or row["revision_triggered"]:
            print(
                f"  - S{row['step']:2d} {row['piece_id']:15s} ({row['region_id']:15s}) | "
                f"clarity={row['worldview_clarity']:.3f} self={row['avatar_self_clarity']:.3f} | "
                f"clusters={row['connected_clusters']} giant={row['giant_component_size']:2d}/{row['total_pieces']} | "
                f"v_snap={row['snap_velocity']:.2f}x | rev={row['revision_triggered']} afford={row['affordance_unlocked']}"
            )

    assert rep.pieces_placed == rep.total_pieces == 16
    assert rep.final_clarity > 0.95
    assert rep.avatar_self_clarity_final > 0.95
    assert rep.final_snap_velocity > rep.initial_snap_velocity
    assert rep.acceleration_factor > 3.0
    assert rep.peak_cluster_count >= 3
    assert rep.final_cluster_count == 1
    assert rep.giant_component_ratio == 1.0
    assert rep.revisions_applied >= 1
    assert rep.hidden_possibilities_discovered >= 12
    assert rep.hazards_vetoed >= 3
    assert rep.curiosity_steps_to_80pct < rep.random_steps_to_80pct
    assert rep.worldview_ia_ratio > 1.25
    assert rep.engrams_stored == 16
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 91 Jigsaw Worldview & Abyssal Reef (Suite 109): "
        f"clarity={rep.initial_clarity:.3f}->{rep.final_clarity:.3f} (self={rep.avatar_self_clarity_final:.3f}), "
        f"clusters={rep.peak_cluster_count}->{rep.final_cluster_count} (giant=100%), "
        f"v_snap={rep.initial_snap_velocity:.2f}x->{rep.final_snap_velocity:.2f}x ({rep.acceleration_factor:.2f}x accel), "
        f"80%_steps={rep.curiosity_steps_to_80pct} vs random={rep.random_steps_to_80pct} (IA_wv={rep.worldview_ia_ratio:.4f}), "
        f"revisions={rep.revisions_applied}, vetoed={rep.hazards_vetoed}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
