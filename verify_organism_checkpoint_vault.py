"""Verification Suite 99: Brick 81 — Signed Organism Checkpoint Vault & Cross-Week Continuity."""

from __future__ import annotations

from model_avatar import OrganismCheckpointVault


def main() -> None:
    rep = OrganismCheckpointVault.run_continuity_benchmark()

    assert rep.engram_merkle_root_match is True
    assert rep.tampered_mastery_blocked is True
    assert rep.erased_engram_blocked is True
    assert rep.wrong_key_blocked is True
    assert rep.restored_engrams_count == rep.week1_engrams_sealed
    assert rep.week2_restored_mastery > rep.week2_cold_mastery
    assert rep.continuity_ia_ratio > 1.3
    assert rep.week2_restored_engrams > rep.week1_engrams_sealed
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 81 Signed Organism Checkpoint Vault (Suite 99): "
        f"root_match={rep.engram_merkle_root_match}, "
        f"security(mastery={rep.tampered_mastery_blocked}, engram={rep.erased_engram_blocked}, key={rep.wrong_key_blocked}), "
        f"engrams={rep.week1_engrams_sealed}->{rep.restored_engrams_count}->{rep.week2_restored_engrams}, "
        f"week2_mastery={rep.week2_restored_mastery:.3f} vs cold={rep.week2_cold_mastery:.3f} "
        f"(IA_cont={rep.continuity_ia_ratio:.4f}), truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
