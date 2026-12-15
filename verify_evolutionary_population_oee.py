"""Verification Suite 165: Brick 148 — Evolutionary Population Dynamics & Open-Ended Selection."""
from __future__ import annotations

import tempfile
from pathlib import Path

from model_avatar.evolutionary_population_oee_engine import (
    EvolutionaryPopulationOEEEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite165_") as tmpdir:
        db_path = Path(tmpdir) / "evolutionary_population_oee.sqlite3"
        engine = EvolutionaryPopulationOEEEngine(db_path=db_path, seed=148)
        try:
            rep = engine.run_evolutionary_oee_suite(pop_size=10, generations=6)
        finally:
            engine.close()

        assert rep.population_size == 10
        assert rep.generations_evolved == 6
        assert rep.total_organisms_evaluated == 60
        assert rep.diploid_conserved_total == 60
        assert rep.constitutional_conserved_total == 60
        assert rep.regime_shift_recovery_delta > 0.0
        assert rep.sexual_beats_asexual_post_shift is True
        assert rep.final_pareto_front_size >= 2
        assert rep.final_genetic_diversity >= 0.04
        assert rep.cumulative_evolutionary_activity >= 40
        assert rep.mean_engrams_final_gen >= 4.0
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.evolution_integrity_e >= 0.99
        assert rep.evolution_ia_vs_asexual_control >= 1.20

        print(
            f"[PASS] Brick 148 Evolutionary Population & OEE (Suite 165): "
            f"pop={rep.population_size}x{rep.generations_evolved} ({rep.total_organisms_evaluated} evals, "
            f"diploid={rep.diploid_conserved_total}/60, const={rep.constitutional_conserved_total}/60) | "
            f"epochA={rep.epoch_a_final_capability:.4f} | epochB={rep.epoch_b_shift_initial_capability:.4f}->"
            f"{rep.epoch_b_final_capability:.4f} (delta={rep.regime_shift_recovery_delta:+.4f}, "
            f"asexual={rep.asexual_epoch_b_final_capability:.4f}) | pareto={rep.final_pareto_front_size} | "
            f"div={rep.final_genetic_diversity:.4f} | OEE_act={rep.cumulative_evolutionary_activity} | "
            f"engrams={rep.mean_engrams_final_gen:.2f} | E_oee={rep.evolution_integrity_e:.4f} | "
            f"IA={rep.evolution_ia_vs_asexual_control:.4f} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
