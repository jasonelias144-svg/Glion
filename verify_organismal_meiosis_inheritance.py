"""Verification Suite 164: Brick 147 — Organismal Meiosis & Dual Intergenerational Inheritance."""
from __future__ import annotations

import tempfile
from pathlib import Path

from model_avatar.organismal_meiosis_inheritance_engine import (
    OrganismalMeiosisInheritanceEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite164_") as tmpdir:
        db_path = Path(tmpdir) / "organismal_meiosis.sqlite3"
        engine = OrganismalMeiosisInheritanceEngine(db_path=db_path, seed=147)
        try:
            rep = engine.run_meiosis_inheritance_suite()
        finally:
            engine.close()

        assert rep.gametes_produced_per_parent == 4
        assert rep.haploid_ploidy_n == 4
        assert rep.nondisjunction_arrest_verified is True
        assert rep.crossover_events_total >= 16
        assert rep.f1_offspring_count == 8
        assert rep.f1_unique_genomes == 8
        assert rep.f1_diploid_conserved == 8
        assert rep.f1_constitutional_conserved == 8
        assert rep.mullers_ratchet_escaped is True
        assert rep.f1_meiotic_mean_fitness > rep.asexual_mean_fitness
        assert rep.baldwin_dual_inheritance_score > rep.f1_meiotic_mean_fitness
        assert rep.cultural_engrams_inherited == 6
        assert rep.weismann_barrier_intact is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.meiosis_integrity_r >= 0.99
        assert rep.meiosis_ia_vs_asexual_baseline >= 1.40

        print(
            f"[PASS] Brick 147 Organismal Meiosis & Dual Inheritance (Suite 164): "
            f"gametes=4/parent (n={rep.haploid_ploidy_n}) | xovers={rep.crossover_events_total} | "
            f"F1={rep.f1_offspring_count} (unique={rep.f1_unique_genomes}/8, diploid={rep.f1_diploid_conserved}/8) | "
            f"asexual={rep.asexual_mean_fitness:.4f} -> F1_mean={rep.f1_meiotic_mean_fitness:.4f} "
            f"(best={rep.f1_best_heterosis_fitness:.4f}) | baldwin={rep.baldwin_dual_inheritance_score:.4f} | "
            f"ratchet_escaped={rep.mullers_ratchet_escaped} | engrams={rep.cultural_engrams_inherited} | "
            f"R_mei={rep.meiosis_integrity_r:.4f} | IA={rep.meiosis_ia_vs_asexual_baseline:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
