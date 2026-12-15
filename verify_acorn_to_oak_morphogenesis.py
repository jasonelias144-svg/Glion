"""Verification Suite 113: Brick 95 — Acorn-to-Oak Fractal Morphogenesis & Multi-Year Sharded SQLite3 Vault."""

from __future__ import annotations

from model_avatar import AcornToOakGrowthEngine


def main() -> None:
    engine = AcornToOakGrowthEngine()
    rep = engine.run_acorn_to_oak_lifecycle(max_shard_bytes=72 * 1024)

    for row in rep.layer_rows:
        print(
            f"  - L{row['layer_idx']} {row['stage_name']:<16} | width={row['horizontal_width']}/{row['optimal_width']} "
            f"| q={row['mean_quality']:.3f} | eta={row['layer_efficiency']:.4f} "
            f"| leverage={row['representational_leverage']:.2f}x | assimilated={row['assimilated_upward']}"
        )

    assert rep.layers_grown == 4
    assert rep.upward_assimilations == 3
    assert rep.total_nodes_created >= 16
    assert rep.fractal_oak_utility > rep.flat_single_layer_utility * 1.5
    assert rep.oak_amplification_ia_ratio > 1.5
    assert rep.premature_ascension_vetoed == 1
    assert rep.horizontal_bloat_vetoed == 1
    assert rep.shards_created >= 3
    assert rep.sealed_backups_verified == rep.shards_created
    assert rep.simulated_corruption_failover_ok is True
    assert rep.nodes_recovered_across_shards == rep.total_nodes_created
    assert rep.engrams_stored == 4
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 95 Acorn-to-Oak Morphogenesis & Sharded SQLite3 Vault (Suite 113): "
        f"layers={rep.layers_grown} (Acorn->Canopy), nodes={rep.total_nodes_created}, "
        f"assimilations={rep.upward_assimilations}, oak_U={rep.fractal_oak_utility:.2f} vs flat={rep.flat_single_layer_utility:.2f} "
        f"(IA_oak={rep.oak_amplification_ia_ratio:.4f}), vetoed={rep.premature_ascension_vetoed + rep.horizontal_bloat_vetoed}/2, "
        f"shards={rep.shards_created}, backups={rep.sealed_backups_verified}, failover={rep.simulated_corruption_failover_ok}, "
        f"recovered={rep.nodes_recovered_across_shards}/{rep.total_nodes_created}, leaks=0"
    )


if __name__ == "__main__":
    main()
