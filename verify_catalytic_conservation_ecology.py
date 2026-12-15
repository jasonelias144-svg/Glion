"""Verification Suite 176: Brick 159 — Catalytic Mass-Conservation Ecology WCP/0.4 World."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.catalytic_conservation_ecology import (
    CatalyticConservationEcologyEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite176_") as tmpdir:
        db_path = Path(tmpdir) / "catalytic_ecology.sqlite3"
        engine = CatalyticConservationEcologyEngine(db_path=db_path, seed=159)
        try:
            rep = engine.run_catalytic_ecology_suite()
        finally:
            engine.close()

        assert rep.all_rules_stoichiometrically_balanced is True
        assert rep.mass_conserved_exact is True
        assert rep.initial_atoms_chno == rep.final_atoms_chno
        assert rep.catalytic_acts_accepted == 12
        assert rep.matter_injection_cheat_refused is True
        assert rep.depleted_reactant_refused is True
        assert rep.deterministic_replay_exact is True
        assert rep.world_time_us_final == 12_000_000
        assert rep.catalyzed_complex_yield > rep.uncatalyzed_control_yield
        assert rep.ed25519_passport_verified is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.catalytic_integrity_c >= 0.99
        assert rep.catalytic_ia_vs_uncatalyzed >= 5.0

        print(
            f"[PASS] Brick 159 Catalytic Mass-Conservation Ecology (Suite 176): "
            f"CHNO={rep.initial_atoms_chno}=={rep.final_atoms_chno} (conserved={rep.mass_conserved_exact}) | "
            f"acts={rep.catalytic_acts_accepted} (cheat_rej={rep.matter_injection_cheat_refused}, "
            f"dep_rej={rep.depleted_reactant_refused}) | replay_exact={rep.deterministic_replay_exact} | "
            f"t_us={rep.world_time_us_final} | yield=(cat={rep.catalyzed_complex_yield} vs ctrl={rep.uncatalyzed_control_yield}) | "
            f"C_cat={rep.catalytic_integrity_c:.4f} | IA={rep.catalytic_ia_vs_uncatalyzed:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
