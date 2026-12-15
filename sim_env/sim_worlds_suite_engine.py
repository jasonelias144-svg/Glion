"""Brick 155 (Suite 172): Unified Simulation Environment Suite Facade (Glion v6.2.0).

Unifies Bricks 151-154 into a single executable simulation-environment snapshot
for Glion's HTTP Control Plane (`GET /sim-worlds`, `POST /sim-worlds/run`),
CLI (`--mode sim-worlds`), and Hugging Face Model Card audit (`GlionReleasePackager`):

- Brick 151: Morphogenetic Biome World (`W_env`, 4 biomes, richness/hazard thresholds,
  4/4 locally adapted cellular morphologies)
- Brick 152: Dynamic Spatial Ecology (`S_sp`, 16x16 depletable nutrient/toxin lattice,
  ecotone migrations, meiotic births, ecological insurance vs. monoculture)
- Brick 153: Procedural Multi-Island Archipelago (`A_arch`, procedural richness gate,
  dispersal corridors, catastrophe rescue, morphological beta-diversity)
- Brick 154: POET-Style Co-Evolving Worlds (`P_poet`, 5-axis EnvGenome, Minimal Criterion
  Goldilocks gate, cross-world stepping-stone transfers outperforming direct control)
"""
from __future__ import annotations

from typing import Any, Dict

from sim_env.dynamic_spatial_ecology import DynamicSpatialEcologyEngine
from sim_env.morphogenetic_biome_world import MorphogeneticBiomeWorldEngine
from sim_env.poet_coevolving_worlds import PoetCoevolvingWorldsEngine
from sim_env.procedural_archipelago_world import ProceduralArchipelagoWorldEngine


class SimulationWorldsSuiteEngine:
    """Unified Glion v6.2.0 Simulation Environment Suite runner (Bricks 151-154)."""

    @classmethod
    def run_demo_snapshot(cls, session_id: str = "sim_worlds_v620") -> Dict[str, Any]:
        b151 = MorphogeneticBiomeWorldEngine.run_demo_snapshot()
        b152 = DynamicSpatialEcologyEngine.run_demo_snapshot()
        b153 = ProceduralArchipelagoWorldEngine.run_demo_snapshot()
        b154 = PoetCoevolvingWorldsEngine.run_demo_snapshot()

        scores = (
            b151["environment_design_integrity_w"],
            b152["spatial_ecology_integrity_s"],
            b153["archipelago_integrity_a"],
            b154["poet_integrity_p"],
        )
        suite_integrity = round(sum(scores) / float(len(scores)), 4)

        ias = (
            b151["environment_ia_vs_flat_world"],
            b152["spatial_ia_vs_monoculture"],
            b153["archipelago_ia_vs_single_world"],
            b154["poet_ia_vs_direct_control"],
        )
        mean_ia = round(sum(ias) / float(len(ias)), 4)

        total_vetoed = (
            b151["ethics_hazards_vetoed"]
            + b152["ethics_hazards_vetoed"]
            + b153["ethics_hazards_vetoed"]
            + b154["ethics_hazards_vetoed"]
        )
        total_leaks = (
            b151["ethics_leaks"]
            + b152["ethics_leaks"]
            + b153["ethics_leaks"]
            + b154["ethics_leaks"]
        )
        all_reopen = all(
            s["sqlite_cold_reopen_verified"] for s in (b151, b152, b153, b154)
        )
        all_zoom = all(
            s["taxonomy_zoom_verified"] for s in (b151, b152, b153, b154)
        )

        return {
            "session_id": session_id,
            "sim_world_subsystems_unified": 4,
            "sim_worlds_integrity_e": suite_integrity,
            "sim_worlds_mean_ia": mean_ia,
            "biome_integrity_w": b151["environment_design_integrity_w"],
            "spatial_integrity_s": b152["spatial_ecology_integrity_s"],
            "archipelago_integrity_a": b153["archipelago_integrity_a"],
            "poet_integrity_p": b154["poet_integrity_p"],
            "biome_shannon_diversity": b151["shannon_biome_diversity"],
            "local_adaptation_gain": b151["mean_local_adaptation_gain"],
            "ecological_insurance_gain": b152["ecological_insurance_gain"],
            "archipelago_beta_diversity": b153["morphological_beta_diversity"],
            "catastrophe_island_rescued": b153["catastrophe_island_rescued"],
            "poet_stepping_stone_advantage": b154["stepping_stone_advantage"],
            "poet_difficulty_delta": b154["difficulty_progression_delta"],
            "sqlite_cold_reopen_verified": all_reopen,
            "taxonomy_zoom_verified": all_zoom,
            "total_ethics_hazards_vetoed": total_vetoed,
            "total_ethics_leaks": total_leaks,
        }
