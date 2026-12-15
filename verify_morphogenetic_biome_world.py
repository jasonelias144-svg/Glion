"""Verification Suite 168: Brick 151 — Multi-Biome Simulation World & Environment-Driven Morphogenesis."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.morphogenetic_biome_world import MorphogeneticBiomeWorldEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite168_") as tmpdir:
        db_path = Path(tmpdir) / "morphogenetic_biome_world.sqlite3"
        engine = MorphogeneticBiomeWorldEngine(db_path=db_path, seed=151)
        try:
            rep = engine.run_biome_morphogenesis_suite()
        finally:
            engine.close()

        assert rep.grid_size == 144
        assert rep.biomes_count == 4
        assert rep.rich_world_passed_thresholds is True
        assert rep.flat_world_rejected is True
        assert rep.lethal_world_rejected is True
        assert rep.shannon_biome_diversity >= 1.25
        assert rep.resource_gradient_std >= 0.14
        assert 0.15 <= rep.hazard_to_nutrient_ratio <= 0.65
        assert rep.carrying_capacity_sustainable is True
        assert rep.morphologies_grown == 4
        assert rep.distinct_morphological_forms == 4
        assert rep.mean_morphological_divergence >= 0.15
        assert rep.all_home_morphologies_win_locally is True
        assert rep.mean_local_adaptation_gain >= 0.25
        assert rep.total_cells_grown == 32
        assert rep.diploid_cells_conserved == 32
        assert rep.constitutional_cells_conserved == 32
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.environment_design_integrity_w >= 0.99
        assert rep.environment_ia_vs_flat_world >= 2.25

        print(
            f"[PASS] Brick 151 Multi-Biome World & Morphogenesis (Suite 168): "
            f"grid=12x12 (4 biomes) | H_biome={rep.shannon_biome_diversity:.4f} | "
            f"res_std={rep.resource_gradient_std:.4f} | haz={rep.hazard_to_nutrient_ratio:.4f} | "
            f"patch={rep.spatial_patchiness:.4f} | flat_rej={rep.flat_world_rejected} | "
            f"lethal_rej={rep.lethal_world_rejected} | forms={rep.distinct_morphological_forms}/4 "
            f"(div={rep.mean_morphological_divergence:.4f}) | home={rep.mean_home_biome_fitness:.4f} vs "
            f"foreign={rep.mean_foreign_biome_fitness:.4f} (+{rep.mean_local_adaptation_gain:.4f}) | "
            f"cells={rep.diploid_cells_conserved}/32 | W_env={rep.environment_design_integrity_w:.4f} | "
            f"IA={rep.environment_ia_vs_flat_world:.4f} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
