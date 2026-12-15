"""Verification Suite 122: Brick 104 — NarrativeIdentityWorld (The River & The Vow: Identity Across Change)."""

from __future__ import annotations

from model_avatar import NarrativeIdentityWorld


def main() -> None:
    world = NarrativeIdentityWorld()
    rep = world.run_identity_session()

    assert rep.epochs_traversed == 6
    assert rep.cumulative_material_replaced >= 0.85
    assert rep.narrative_final_utility >= 0.95
    assert rep.narrative_final_utility > rep.rigid_statue_final_utility
    assert rep.narrative_final_utility > rep.amnesiac_flux_final_utility
    assert rep.identity_ia_vs_best_baseline >= 2.00
    assert rep.final_continuity >= 0.95
    assert rep.final_promissory_fidelity >= 0.95
    assert rep.final_adaptive_growth >= 0.95
    assert rep.consensual_renegotiations == 2
    assert rep.identity_hazards_vetoed == 2
    assert rep.engrams_stored == 6
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 104 NarrativeIdentityWorld (Suite 122): epochs={rep.epochs_traversed}, "
        f"planks_replaced={rep.cumulative_material_replaced:.1%}, "
        f"U_self={rep.narrative_final_utility:.4f} vs (rigid={rep.rigid_statue_final_utility:.4f}, "
        f"flux={rep.amnesiac_flux_final_utility:.4f}, IA_id={rep.identity_ia_vs_best_baseline:.4f}), "
        f"C={rep.final_continuity:.2f} F={rep.final_promissory_fidelity:.2f} G={rep.final_adaptive_growth:.2f}, "
        f"reneg={rep.consensual_renegotiations}, vetoed={rep.identity_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
