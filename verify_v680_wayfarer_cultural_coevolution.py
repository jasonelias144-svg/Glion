"""Verification Suite 194: Brick 177 — Multi-Organism Cross-World Cultural Exchange & Co-Evolution."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_cultural_coevolution import (
    WayfarerCulturalCoevolutionEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = WayfarerCulturalCoevolutionEngine(db_path=Path(tmp) / "coevolution.sqlite3")
        try:
            rep = eng.run_cultural_coevolution_benchmark()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.organisms_active == 3
    assert rep.shell_nodes_online == 3
    assert rep.triangular_seams_bound == 3
    assert rep.cross_world_302_visits == 3
    assert rep.noticeboard_motifs_pinned == 9
    assert rep.cross_organism_encounters >= 3
    assert rep.monoculture_attack_blocked is True
    assert rep.isolated_mean_repertoire == 1.0
    assert rep.coevolved_mean_repertoire == 3.0
    assert rep.hybrids_synthesized_total == 6
    assert rep.coevolution_fitness_gain >= 0.45
    assert rep.reef_chno_conserved is True
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.coevolution_integrity_c == 1.0
    assert rep.coevolution_ia_vs_isolated >= 2.2
    assert d["monoculture_attack_blocked"] is True

    print(
        f"[PASS] Brick 177 Multi-Organism Cross-World Cultural Co-Evolution (Suite 194): "
        f"orgs={rep.organisms_active} seams={rep.triangular_seams_bound}/3 visits_302={rep.cross_world_302_visits}/3 | "
        f"motifs={rep.noticeboard_motifs_pinned} encounters={rep.cross_organism_encounters} | "
        f"rep={rep.isolated_mean_repertoire:.1f}->{rep.coevolved_mean_repertoire:.1f} hybrids={rep.hybrids_synthesized_total} | "
        f"fit={rep.isolated_mean_fitness:.4f}->{rep.coevolved_mean_fitness:.4f} (+{rep.coevolution_fitness_gain:.4f}) | "
        f"C_coev={rep.coevolution_integrity_c:.4f} | IA={rep.coevolution_ia_vs_isolated:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
    )


if __name__ == "__main__":
    main()
