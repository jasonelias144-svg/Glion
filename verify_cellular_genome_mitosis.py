"""Verification Suite 162: Brick 145 — Glion Cellular Genome & Mitosis Engine."""
from __future__ import annotations

import tempfile
from pathlib import Path

from model_avatar.cellular_genome_mitosis_engine import (
    CANONICAL_PLOIDY_2N,
    CellularGenomeMitosisEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite162_") as tmpdir:
        db_path = Path(tmpdir) / "cellular_genome_mitosis.sqlite3"
        engine = CellularGenomeMitosisEngine(db_path=db_path, seed=145)
        try:
            rep = engine.run_cellular_mitosis_suite()
        finally:
            engine.close()

        assert rep.founder_ploidy_2n == CANONICAL_PLOIDY_2N == 8
        assert rep.founder_loci_total == 26
        assert rep.immutable_centromeres_count == 4
        assert rep.clonal_generations == 3
        assert rep.total_cells_produced == 15
        assert rep.leaf_cells_count == 8
        assert rep.diploid_cells_conserved == 15
        assert rep.constitutional_cells_conserved == 15
        assert rep.mean_replication_fidelity >= 0.995
        assert rep.total_proofread_repairs >= 14
        assert rep.aneuploidy_arrest_verified is True
        assert rep.distinct_epigenetic_fates == 5
        assert rep.mean_phenotype_divergence_across_fates > 0.08
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.mitosis_integrity_m >= 0.99
        assert rep.mitosis_ia_vs_best_baseline >= 2.20

        print(
            f"[PASS] Brick 145 Cellular Genome & Mitosis (Suite 162): "
            f"ploidy=2n={rep.founder_ploidy_2n} | loci={rep.founder_loci_total} | "
            f"cells={rep.total_cells_produced} (leaves={rep.leaf_cells_count}) | "
            f"diploid={rep.diploid_cells_conserved}/15 | const={rep.constitutional_cells_conserved}/15 | "
            f"fidelity={rep.mean_replication_fidelity:.6f} | repairs={rep.total_proofread_repairs} | "
            f"aneuploidy_arrest={rep.aneuploidy_arrest_verified} | fates={rep.distinct_epigenetic_fates}/5 | "
            f"div={rep.mean_phenotype_divergence_across_fates:.4f} | M_mit={rep.mitosis_integrity_m:.4f} | "
            f"IA={rep.mitosis_ia_vs_best_baseline:.4f} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
