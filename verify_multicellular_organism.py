"""Verification Suite 163: Brick 146 — Multi-Cellular Glion Organism Engine."""
from __future__ import annotations

import tempfile
from pathlib import Path

from model_avatar.multicellular_organism_engine import MultiCellularOrganismEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite163_") as tmpdir:
        db_path = Path(tmpdir) / "multicellular_organism.sqlite3"
        engine = MultiCellularOrganismEngine(db_path=db_path, seed=146)
        try:
            rep = engine.run_multicellular_lifecycle()
        finally:
            engine.close()

        assert rep.tissues_formed == 5
        assert rep.tissues_total == 5
        assert rep.initial_somatic_cells == 8
        assert rep.final_somatic_cells == 8
        assert rep.diploid_cells_final == 8
        assert rep.constitutional_cells_final == 8
        assert rep.euler_stability_verified is True
        assert rep.gap_junction_edges == 7
        assert rep.reflex_arc_activated is True
        assert rep.reflex_peak_motor_drive >= 0.45
        assert rep.immune_wave_tissues_reached == 5
        assert rep.apoptosis_events == 1
        assert rep.regeneration_events == 1
        assert rep.post_recovery_homeostasis >= 0.65
        assert rep.organism_fitness_score >= 0.90
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.multicellular_integrity_o >= 0.95
        assert rep.multicellular_ia_vs_single_cell >= 2.25

        print(
            f"[PASS] Brick 146 Multi-Cellular Glion Organism (Suite 163): "
            f"tissues={rep.tissues_formed}/5 | cells={rep.final_somatic_cells}/8 (diploid={rep.diploid_cells_final}/8) | "
            f"euler={rep.euler_stability_verified} | peak_motor={rep.reflex_peak_motor_drive:.4f} | "
            f"immune_wave={rep.immune_wave_tissues_reached}/5 | apoptosis={rep.apoptosis_events} | "
            f"regen={rep.regeneration_events} | homeo={rep.post_recovery_homeostasis:.4f} | "
            f"fitness={rep.organism_fitness_score:.4f} | O_mc={rep.multicellular_integrity_o:.4f} | "
            f"IA={rep.multicellular_ia_vs_single_cell:.4f} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
