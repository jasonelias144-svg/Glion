"""Verification Suite 171: Brick 154 — POET-Style Co-Evolving Environment-Organism Engine."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.poet_coevolving_worlds import PoetCoevolvingWorldsEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite171_") as tmpdir:
        db_path = Path(tmpdir) / "poet_coevolving_worlds.sqlite3"
        engine = PoetCoevolvingWorldsEngine(db_path=db_path, seed=154)
        try:
            rep = engine.run_poet_coevolution_suite(epochs=5)
        finally:
            engine.close()

        assert rep.epochs_run == 5
        assert rep.active_environments_final >= 3
        assert rep.environments_admitted_mc >= 2
        assert rep.trivial_world_rejected_mc is True
        assert rep.impossible_world_rejected_mc is True
        assert rep.difficulty_progression_delta >= 0.08
        assert rep.poet_stepping_stone_target_score > rep.direct_control_target_score
        assert rep.stepping_stone_advantage >= 0.08
        assert rep.all_pair_organisms_diploid is True
        assert rep.all_pair_organisms_constitutional is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.poet_integrity_p >= 0.99
        assert rep.poet_ia_vs_direct_control >= 1.35

        print(
            f"[PASS] Brick 154 POET Co-Evolving Worlds (Suite 171): "
            f"envs={rep.active_environments_final} (mc_admitted={rep.environments_admitted_mc}, "
            f"triv_rej={rep.trivial_world_rejected_mc}, imp_rej={rep.impossible_world_rejected_mc}) | "
            f"diff={rep.initial_cradle_difficulty:.4f}->{rep.max_evolved_env_difficulty:.4f} (+{rep.difficulty_progression_delta:.4f}) | "
            f"transfers={rep.cross_world_transfers_total} | target=(direct={rep.direct_control_target_score:.4f} vs "
            f"POET={rep.poet_stepping_stone_target_score:.4f}, gain=+{rep.stepping_stone_advantage:.4f}) | "
            f"P_poet={rep.poet_integrity_p:.4f} | IA={rep.poet_ia_vs_direct_control:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
