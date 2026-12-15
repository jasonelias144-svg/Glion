"""Verification Suite 169: Brick 152 — Dynamic Spatial Ecology, Seasonal Shocks & Embodied Foraging."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.dynamic_spatial_ecology import DynamicSpatialEcologyEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite169_") as tmpdir:
        db_path = Path(tmpdir) / "dynamic_spatial_ecology.sqlite3"
        engine = DynamicSpatialEcologyEngine(db_path=db_path, seed=152)
        try:
            rep = engine.run_spatial_ecology_suite()
        finally:
            engine.close()

        assert rep.grid_size == 144
        assert rep.simulation_ticks == 30
        assert rep.initial_agents == 16
        assert rep.diverse_survival_rate > rep.monoculture_survival_rate
        assert rep.ecological_insurance_gain > 0.0
        assert rep.ecotone_migrations_total >= 4
        assert rep.spatial_meiotic_births >= 2
        assert rep.all_survivors_and_births_diploid is True
        assert rep.all_survivors_and_births_constitutional is True
        assert rep.final_mean_grid_nutrient >= 0.25
        assert rep.archetypes_surviving >= 3
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.spatial_ecology_integrity_s >= 0.90
        assert rep.spatial_ia_vs_monoculture >= 1.10

        print(
            f"[PASS] Brick 152 Dynamic Spatial Ecology (Suite 169): "
            f"ticks={rep.simulation_ticks} | diverse={rep.diverse_survivors}/16 ({rep.diverse_survival_rate:.2%}) vs "
            f"mono={rep.monoculture_survivors}/16 ({rep.monoculture_survival_rate:.2%}, gain=+{rep.ecological_insurance_gain:.4f}) | "
            f"migrations={rep.ecotone_migrations_total} | births={rep.spatial_meiotic_births} | "
            f"archetypes={rep.archetypes_surviving}/4 | nut={rep.final_mean_grid_nutrient:.4f} | "
            f"S_sp={rep.spatial_ecology_integrity_s:.4f} | IA={rep.spatial_ia_vs_monoculture:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
