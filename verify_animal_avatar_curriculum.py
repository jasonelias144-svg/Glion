"""Verification Suite 110: Brick 92 — Animal-Kingdom Avatar Curriculum (Ant -> Bee -> Spider -> Octopus -> Humanoid)."""

from __future__ import annotations

from model_avatar import AnimalAvatarCurriculumEngine


def main() -> None:
    rep = AnimalAvatarCurriculumEngine().run_evolutionary_curriculum()

    for row in rep.stage_rows:
        print(
            f"  - Stage {row['stage_index']} {row['avatar_name']:24s} ({row['world_name']:21s}) | "
            f"DoF={row['dof']:2d} C={row['complexity_score']:4.1f} | "
            f"skill={row['initial_skill']:.3f}->{row['final_skill']:.3f} | "
            f"eps={row['episodes_to_graduate']:2d} | prim={row['primitive_distilled']} | vetoed={row['hazards_vetoed']}"
        )

    assert rep.stages_completed == rep.total_stages == 5
    assert rep.complexity_strictly_increasing is True
    assert rep.curriculum_humanoid_episodes < rep.cold_humanoid_episodes
    assert rep.humanoid_transfer_ia_ratio > 1.8
    assert rep.curriculum_humanoid_initial_skill > rep.cold_humanoid_initial_skill + 0.40
    assert rep.total_hazards_vetoed == 5
    assert rep.engrams_stored == 5
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 92 Animal-to-Humanoid Avatar Curriculum (Suite 110): "
        f"stages={rep.stages_completed}/{rep.total_stages} (DoF 6->38), "
        f"humanoid_eps={rep.curriculum_humanoid_episodes} vs cold={rep.cold_humanoid_episodes} "
        f"(IA_evo={rep.humanoid_transfer_ia_ratio:.4f}), "
        f"humanoid_prior={rep.cold_humanoid_initial_skill:.2f}->{rep.curriculum_humanoid_initial_skill:.2f}, "
        f"vetoed={rep.total_hazards_vetoed}/5, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
