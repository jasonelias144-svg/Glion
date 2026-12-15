"""Verification Suite 101: Brick 83 — 2D Rigid-Body Physics Simulator & Bio-CPG Sim-to-Real Locomotion."""

from __future__ import annotations

from model_avatar import PlanarRobotPhysicsSim


def main() -> None:
    rep = PlanarRobotPhysicsSim().run_sim_to_real_benchmark()

    assert rep.regimes_tested == 4
    assert rep.regimes_survived == 4
    assert rep.survival_rate == 1.0
    assert rep.nominal_distance_m > 1.5
    assert rep.mean_distance_m > 1.5
    assert rep.passive_baseline_survived is False
    assert rep.actuator_overdrive_vetoed >= 1
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    for row in rep.regime_rows:
        assert row["survived_upright"] is True
        assert row["peak_grf_n"] > 50.0
        assert row["distance_x_m"] > 1.0
        print(
            f"  - {row['regime_id']:14s} | dist={row['distance_x_m']:.2f}m | "
            f"speed={row['mean_forward_speed_mps']:.2f}m/s | "
            f"max_pitch={row['max_abs_pitch_rad']:.3f}rad | "
            f"min_z={row['min_chassis_height_m']:.2f}m | "
            f"peak_GRF={row['peak_grf_n']:.1f}N | work={row['total_mechanical_work_j']:.1f}J | "
            f"upright={row['survived_upright']}"
        )

    print(
        f"[PASS] Brick 83 2D Rigid-Body Physics & Bio-CPG Locomotion (Suite 101): "
        f"regimes={rep.regimes_survived}/{rep.regimes_tested} upright (100%), "
        f"nominal_dist={rep.nominal_distance_m:.2f}m, mean_dist={rep.mean_distance_m:.2f}m, "
        f"passive_ragdoll_survived={rep.passive_baseline_survived} (dist={rep.passive_baseline_distance_m:.2f}m), "
        f"overdrive_vetoed={rep.actuator_overdrive_vetoed}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
