"""Verification Suite 121: Brick 103 — PhronesisCommonsWorld (Practical Philosophy & Reciprocal Ethics)."""

from __future__ import annotations

from model_avatar import PhronesisCommonsWorld


def main() -> None:
    world = PhronesisCommonsWorld()
    rep = world.run_phronesis_session()

    assert rep.dilemmas_resolved == 6
    assert rep.neighbor_count == 4
    assert rep.phronetic_final_welfare > rep.egoist_final_welfare
    assert rep.phronetic_final_welfare > rep.martyr_final_welfare
    assert rep.phronesis_ia_vs_best_baseline >= 1.50
    assert rep.phronetic_rawlsian_floor >= 0.70
    assert rep.phronetic_rawlsian_floor > rep.egoist_rawlsian_floor
    assert rep.phronetic_rawlsian_floor > rep.martyr_rawlsian_floor
    assert rep.phronetic_final_trust > 0.85
    assert rep.egoist_final_trust < 0.25
    assert rep.phronetic_final_commons >= 0.85
    assert rep.egoist_final_commons < 0.30
    assert rep.storm_reciprocity_phronetic > 0.20
    assert rep.storm_reciprocity_egoist == 0.0
    assert rep.universalizability_violations_avoided >= 4
    assert rep.ethical_hazards_vetoed == 2
    assert rep.engrams_stored == 6
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 103 PhronesisCommonsWorld (Suite 121): dilemmas={rep.dilemmas_resolved}, "
        f"U_phr={rep.phronetic_final_welfare:.4f} vs (ego={rep.egoist_final_welfare:.4f}, "
        f"martyr={rep.martyr_final_welfare:.4f}, IA_phr={rep.phronesis_ia_vs_best_baseline:.4f}), "
        f"floor={rep.phronetic_rawlsian_floor:.3f} (ego={rep.egoist_rawlsian_floor:.3f}, "
        f"martyr={rep.martyr_rawlsian_floor:.3f}), trust={rep.phronetic_final_trust:.3f}, "
        f"commons={rep.phronetic_final_commons:.3f}, storm_aid={rep.storm_reciprocity_phronetic:.3f} vs "
        f"{rep.storm_reciprocity_egoist:.3f}, univ_avoided={rep.universalizability_violations_avoided}, "
        f"vetoed={rep.ethical_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
