"""Verification Suite 135: Brick 117 — Inter-Academy First Contact & Rosetta Epistemic Federation."""

from __future__ import annotations

from model_avatar import InterAcademyFederationEngine


def main() -> None:
    engine = InterAcademyFederationEngine()
    rep = engine.run_federation(session_id="verify_federation_v47")

    assert rep.alpha_initial_nodes == 32
    assert rep.beta_initial_nodes == 28
    assert rep.alpha_final_nodes == 33
    assert rep.beta_final_nodes == 29
    assert rep.rosetta_pairs_verified == 3
    assert rep.mean_rosetta_translation_fidelity == 1.0
    assert rep.native_sovereignty_index == 1.0
    assert rep.joint_discovery_id == "federated_harmonic_commons_protocol"
    assert rep.emergent_synthesis_score >= 0.90
    assert rep.both_academies_verified_after_reopen is True
    assert rep.federation_fitness >= 0.95
    assert rep.federation_ia_vs_best_baseline >= 2.20
    assert rep.diplomatic_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 117 Inter-Academy First Contact & Rosetta Federation (Suite 135): "
        f"alpha={rep.alpha_initial_nodes}->{rep.alpha_final_nodes}, "
        f"beta={rep.beta_initial_nodes}->{rep.beta_final_nodes}, "
        f"rosetta={rep.rosetta_pairs_verified}/3 (fid={rep.mean_rosetta_translation_fidelity:.2f}), "
        f"sovereignty={rep.native_sovereignty_index:.2f}, synth={rep.emergent_synthesis_score:.2f}, "
        f"U_fed={rep.federation_fitness:.4f} vs (iso={rep.isolation_baseline_fitness:.4f}, "
        f"colonial={rep.colonial_baseline_fitness:.4f}, IA_fed={rep.federation_ia_vs_best_baseline:.4f}), "
        f"reopen_zoom=2/2, vetoed={rep.diplomatic_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
