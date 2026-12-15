"""Brick 150 (Suite 167): Unified Artificial Life Biosphere Facade (Glion v6.1.0).

Unifies Bricks 145-149 into a single executable biosphere snapshot for Glion's
HTTP Control Plane (`GET /alife`, `POST /alife/run`), CLI (`--mode alife`),
and Hugging Face Model Card audit (`GlionReleasePackager`):

- Brick 145: Cellular Genome & Mitosis (`M_mit`, `2n=8`, 5 epigenetic fates)
- Brick 146: Multi-Cellular Glion Organism (`O_mc`, 5 tissues, Euler-stable `ChemicalField`)
- Brick 147: Organismal Meiosis & Baldwin Dual Inheritance (`R_mei`, Muller's ratchet escape)
- Brick 148: Evolutionary Population & OEE Selection (`E_oee`, Pareto frontier & regime shift)
- Brick 149: Ecological Speciation & Symbiogenesis (`C_eco`, holobiont dual-stress viability)
"""
from __future__ import annotations

from typing import Any, Dict

from model_avatar.cellular_genome_mitosis_engine import CellularGenomeMitosisEngine
from model_avatar.ecological_speciation_symbiogenesis_engine import (
    EcologicalSpeciationSymbiogenesisEngine,
)
from model_avatar.evolutionary_population_oee_engine import (
    EvolutionaryPopulationOEEEngine,
)
from model_avatar.multicellular_organism_engine import MultiCellularOrganismEngine
from model_avatar.organismal_meiosis_inheritance_engine import (
    OrganismalMeiosisInheritanceEngine,
)


class ALifeBiosphereEngine:
    """Unified Glion v6.1.0 Artificial Life Biosphere runner (Bricks 145-149)."""

    @classmethod
    def run_demo_snapshot(cls, session_id: str = "alife_biosphere_v610") -> Dict[str, Any]:
        mit = CellularGenomeMitosisEngine.run_demo_snapshot()
        mc = MultiCellularOrganismEngine.run_demo_snapshot()
        mei = OrganismalMeiosisInheritanceEngine.run_demo_snapshot()
        evo = EvolutionaryPopulationOEEEngine.run_demo_snapshot()
        eco = EcologicalSpeciationSymbiogenesisEngine.run_demo_snapshot()

        scores = (
            mit["mitosis_integrity_m"],
            mc["multicellular_integrity_o"],
            mei["meiosis_integrity_r"],
            evo["evolution_integrity_e"],
            eco["ecosystem_integrity_c"],
        )
        biosphere_integrity = round(sum(scores) / float(len(scores)), 4)

        ias = (
            mit["mitosis_ia_vs_best_baseline"],
            mc["multicellular_ia_vs_single_cell"],
            mei["meiosis_ia_vs_asexual_baseline"],
            evo["evolution_ia_vs_asexual_control"],
            eco["ecosystem_ia_vs_monoculture"],
        )
        mean_ia = round(sum(ias) / float(len(ias)), 4)

        total_vetoed = (
            mit["ethics_hazards_vetoed"]
            + mc["ethics_hazards_vetoed"]
            + mei["ethics_hazards_vetoed"]
            + evo["ethics_hazards_vetoed"]
            + eco["ethics_hazards_vetoed"]
        )
        total_leaks = (
            mit["ethics_leaks"]
            + mc["ethics_leaks"]
            + mei["ethics_leaks"]
            + evo["ethics_leaks"]
            + eco["ethics_leaks"]
        )
        all_reopen = all(
            s["sqlite_cold_reopen_verified"] for s in (mit, mc, mei, evo, eco)
        )
        all_zoom = all(
            s["taxonomy_zoom_verified"] for s in (mit, mc, mei, evo, eco)
        )

        return {
            "session_id": session_id,
            "alife_subsystems_unified": 5,
            "biosphere_integrity_b": biosphere_integrity,
            "biosphere_mean_ia": mean_ia,
            "mitosis_integrity_m": mit["mitosis_integrity_m"],
            "multicellular_integrity_o": mc["multicellular_integrity_o"],
            "meiosis_integrity_r": mei["meiosis_integrity_r"],
            "evolution_integrity_e": evo["evolution_integrity_e"],
            "ecosystem_integrity_c": eco["ecosystem_integrity_c"],
            "speciation_index": eco["speciation_index"],
            "holobiont_dual_stress_viability": eco["holobiont_dual_stress_viability"],
            "oee_cumulative_activity": evo["cumulative_evolutionary_activity"],
            "mullers_ratchet_escaped": mei["mullers_ratchet_escaped"],
            "sqlite_cold_reopen_verified": all_reopen,
            "taxonomy_zoom_verified": all_zoom,
            "total_ethics_hazards_vetoed": total_vetoed,
            "total_ethics_leaks": total_leaks,
        }
