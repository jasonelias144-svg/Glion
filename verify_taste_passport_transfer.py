"""Verification Suite 86: Brick 68 — Signed Taste Passports & Cross-Domain Style Transfer."""

from __future__ import annotations

from model_avatar import TastePassportTransferEngine


def main() -> None:
    rep = TastePassportTransferEngine.run_cross_domain_benchmark()

    assert rep.same_domain_exact_restore is True
    assert rep.tampered_weights_blocked is True
    assert rep.wiped_veto_blocked is True
    assert rep.wrong_key_blocked is True
    assert rep.domains_transferred == 2
    assert rep.mean_kl_reduction_pct > 75.0
    assert rep.mean_warm_start_gain > 1.0
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    for dr in rep.domain_results:
        assert dr["warm_initial_kl"] < dr["cold_initial_kl"]
        assert dr["warm_first_draft_taste"] > dr["cold_first_draft_taste"]
        assert dr["warm_post_round1_kl"] < dr["cold_post_round1_kl"]
        assert dr["veto_history_preserved"] is True

    print(
        f"[PASS] Brick 68 Signed Taste Passports & Cross-Domain Style Transfer: "
        f"same_domain_exact={rep.same_domain_exact_restore}, "
        f"security(tamper={rep.tampered_weights_blocked}, wipe={rep.wiped_veto_blocked}, key={rep.wrong_key_blocked}), "
        f"domains={rep.domains_transferred} (music+science), "
        f"mean_KL_reduction={rep.mean_kl_reduction_pct:.2f}%, "
        f"mean_warm_gain={rep.mean_warm_start_gain:.4f}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
