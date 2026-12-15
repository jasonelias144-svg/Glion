"""Verification Suite 88: Brick 70 — Multi-Creator Creative Ensemble & Nash-Bargained Taste Consensus."""

from __future__ import annotations

from model_avatar import CreativeEnsembleEngine


def main() -> None:
    rep = CreativeEnsembleEngine().run_ensemble_benchmark()

    assert rep.members_admitted == 3
    assert rep.forged_member_blocked is True
    assert rep.ensemble_nsw > rep.best_dictator_nsw
    assert rep.ensemble_ia_ratio > 1.0
    assert rep.rawlsian_floor_improved is True
    assert rep.ensemble_rawlsian_floor > rep.worst_dictator_rawlsian_floor
    assert rep.sandbox_promoted >= 1
    assert rep.sandbox_tossed >= 3
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    for mo in rep.member_outcomes:
        assert mo["minority_floor_gain"] > 0.0

    print(
        f"[PASS] Brick 70 Multi-Creator Creative Ensemble: "
        f"members={rep.members_admitted} (forged_blocked={rep.forged_member_blocked}), "
        f"NSW={rep.ensemble_nsw:.4f} vs best_dictator={rep.best_dictator_nsw:.4f} (IA_ens={rep.ensemble_ia_ratio:.4f}), "
        f"Rawlsian_floor={rep.worst_dictator_rawlsian_floor:.4f}->{rep.ensemble_rawlsian_floor:.4f}, "
        f"sandbox(exp={rep.sandbox_expanded}, prom={rep.sandbox_promoted}, tossed={rep.sandbox_tossed}), "
        f"truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
