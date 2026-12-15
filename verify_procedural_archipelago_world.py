"""Verification Suite 170: Brick 153 — Multi-World Archipelago & Procedural Environment Generator."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.procedural_archipelago_world import ProceduralArchipelagoWorldEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite170_") as tmpdir:
        db_path = Path(tmpdir) / "procedural_archipelago_world.sqlite3"
        engine = ProceduralArchipelagoWorldEngine(db_path=db_path, seed=153)
        try:
            rep = engine.run_archipelago_radiation_suite()
        finally:
            engine.close()

        assert rep.candidates_evaluated == 6
        assert rep.islands_admitted == 4
        assert rep.degenerate_candidates_rejected == 2
        assert rep.all_islands_passed_richness_thresholds is True
        assert rep.mean_island_shannon_diversity >= 1.25
        assert rep.corridor_edges == 5
        assert rep.total_dispersal_events >= 10
        assert rep.total_meiotic_colonist_births >= 10
        assert rep.catastrophe_island_rescued is True
        assert rep.all_organisms_diploid is True
        assert rep.all_organisms_constitutional is True
        assert rep.unique_genomes_archipelago >= 20
        assert rep.morphological_beta_diversity >= 0.08
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.archipelago_integrity_a >= 0.99
        assert rep.archipelago_ia_vs_single_world >= 2.10

        print(
            f"[PASS] Brick 153 Procedural Archipelago World (Suite 170): "
            f"admitted={rep.islands_admitted}/4 (deg_rej={rep.degenerate_candidates_rejected}/2) | "
            f"mean_H={rep.mean_island_shannon_diversity:.4f} | dispersals={rep.total_dispersal_events} | "
            f"births={rep.total_meiotic_colonist_births} | rescued={rep.catastrophe_island_rescued} | "
            f"orgs={rep.total_organisms_final} (unique={rep.unique_genomes_archipelago}) | "
            f"beta_div={rep.morphological_beta_diversity:.4f} | A_arch={rep.archipelago_integrity_a:.4f} | "
            f"IA={rep.archipelago_ia_vs_single_world:.4f} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
