"""Verification Suite 166: Brick 149 — Ecological Speciation, Niche Construction & Symbiogenesis."""
from __future__ import annotations

import tempfile
from pathlib import Path

from model_avatar.ecological_speciation_symbiogenesis_engine import (
    EcologicalSpeciationSymbiogenesisEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite166_") as tmpdir:
        db_path = Path(tmpdir) / "ecological_speciation_symbiogenesis.sqlite3"
        engine = EcologicalSpeciationSymbiogenesisEngine(db_path=db_path, seed=149)
        try:
            rep = engine.run_speciation_symbiogenesis_suite()
        finally:
            engine.close()

        assert rep.biomes_simulated == 2
        assert rep.speciation_achieved is True
        assert rep.speciation_index >= 1.50
        assert rep.niche_euler_stable is True
        assert rep.niche_construction_gain >= 0.20
        assert rep.coevolution_carrying_balance > rep.monoculture_carrying_balance
        assert rep.symbiogenesis_gain >= 0.12
        assert rep.holobiont_dual_stress_viability > rep.pelagic_dual_stress_viability
        assert rep.holobiont_dual_stress_viability > rep.abyssal_dual_stress_viability
        assert rep.holobiont_diploid_conserved is True
        assert rep.holobiont_constitutional_intact is True
        assert rep.holobiont_engrams_total == 6
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.ecosystem_integrity_c >= 0.99
        assert rep.ecosystem_ia_vs_monoculture >= 1.50

        print(
            f"[PASS] Brick 149 Ecological Speciation & Symbiogenesis (Suite 166): "
            f"spec_idx={rep.speciation_index:.4f} (inter={rep.inter_species_distance:.4f}/intra={rep.intra_species_distance:.4f}) | "
            f"niche_bal={rep.monoculture_carrying_balance:.4f}->{rep.coevolution_carrying_balance:.4f} "
            f"(+{rep.niche_construction_gain:.4f}) | dual_stress=(pel={rep.pelagic_dual_stress_viability:.4f}, "
            f"aby={rep.abyssal_dual_stress_viability:.4f}, holo={rep.holobiont_dual_stress_viability:.4f}, "
            f"symbio=+{rep.symbiogenesis_gain:.4f}) | engrams={rep.holobiont_engrams_total} | "
            f"C_eco={rep.ecosystem_integrity_c:.4f} | IA={rep.ecosystem_ia_vs_monoculture:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
