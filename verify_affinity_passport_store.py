"""Verification Suite 70: Brick 52 — Signed Operator-Suit Affinity Passports & Cross-Suit Portability."""

from __future__ import annotations

import copy
import tempfile
from pathlib import Path

from model_avatar import AffinityPassportStore, LiveDockingController, OperatorCoAdaptationMemory


def main() -> None:
    secret = "glion-mesh-passport-hmac-key"

    # 1. Build co-adaptation history on Suit Alpha (1 vetoed blind spot + 3 safe maneuvers)
    suit_alpha = LiveDockingController(world_id="world_alpha")
    suit_alpha.dock("op_tony", "human", "Tony Stark", mode="copilot_amplified")
    suit_alpha.submit_intent("hazard_burn_blind", confidence=0.90, rationale="Rush gap")
    for _ in range(3):
        suit_alpha.submit_intent("precision_dock_vector", confidence=0.95, rationale="Aligned burn")
    alpha_rec = suit_alpha.memory.get("op_tony")
    assert alpha_rec is not None
    assert alpha_rec.vetoed_steps == 1 and alpha_rec.safe_steps == 3
    assert alpha_rec.blind_spots == {"hazard_burn_blind": 1}

    with tempfile.TemporaryDirectory() as tmp:
        passport_path = Path(tmp) / "op_tony_passport.json"
        passport = AffinityPassportStore.save_passport_file(
            passport_path,
            memory=suit_alpha.memory,
            operator_id="op_tony",
            source_suit_id="suit_alpha",
            signing_secret=secret,
        )

        # 2. Tamper Defense: forging trust_score or wiping blind_spots must fail HMAC check
        forged_trust = copy.deepcopy(passport)
        forged_trust["payload"]["affinity"]["trust_score"] = 1.0
        forged_trust_blocked = False
        try:
            AffinityPassportStore.import_passport(
                forged_trust, OperatorCoAdaptationMemory(), "suit_beta", secret
            )
        except ValueError:
            forged_trust_blocked = True
        assert forged_trust_blocked is True

        wiped_blindspot = copy.deepcopy(passport)
        wiped_blindspot["payload"]["affinity"]["blind_spots"] = {}
        wiped_blindspot_blocked = False
        try:
            AffinityPassportStore.import_passport(
                wiped_blindspot, OperatorCoAdaptationMemory(), "suit_beta", secret
            )
        except ValueError:
            wiped_blindspot_blocked = True
        assert wiped_blindspot_blocked is True

        wrong_key_blocked = False
        try:
            AffinityPassportStore.load_passport_file(
                passport_path, OperatorCoAdaptationMemory(), "suit_beta", "wrong-secret"
            )
        except ValueError:
            wrong_key_blocked = True
        assert wrong_key_blocked is True

        # 3. Same-Suit Restart Recovery (exact trust & synergy preserved)
        restarted_alpha_mem = OperatorCoAdaptationMemory()
        restored_same = AffinityPassportStore.load_passport_file(
            passport_path, restarted_alpha_mem, "suit_alpha", secret
        )
        assert restored_same.trust_score == alpha_rec.trust_score
        assert restored_same.synergy_bonus == alpha_rec.synergy_bonus
        assert restored_same.blind_spots == {"hazard_burn_blind": 1}

        # 4. Cross-Suit Portability (Suit Alpha -> Suit Beta):
        #    100% of blind spots preserved, trust conservatively damped, head-start synergy retained
        suit_beta = LiveDockingController(world_id="world_beta")
        imported_beta = AffinityPassportStore.load_passport_file(
            passport_path,
            target_memory=suit_beta.memory,
            target_suit_id="suit_beta",
            signing_secret=secret,
            cross_suit_damping=0.85,
        )
        assert imported_beta.blind_spots == {"hazard_burn_blind": 1}
        assert imported_beta.synergy_bonus > suit_beta.memory.base_synergy
        assert imported_beta.trust_score != alpha_rec.trust_score  # conservative cross-suit damping applied

        # Docking into Suit Beta immediately shows returning_operator=True & blind-spot HUD warning!
        beta_dock = suit_beta.dock("op_tony", "human", "Tony Stark", mode="copilot_amplified")
        assert beta_dock["returning_operator"] is True
        assert len(beta_dock["hud"]["proactive_hud_warnings"]) == 1
        beta_step = suit_beta.submit_intent("precision_dock_vector", confidence=0.96, rationale="Cross-suit burn")
        assert beta_step["step"]["world_reward"] > 1.35
        assert beta_step["external_monologue_leaks"] == 0

        print(
            f"[PASS] Brick 52 Signed Affinity Passports: "
            f"forged_trust_blocked={forged_trust_blocked}, "
            f"wiped_blindspot_blocked={wiped_blindspot_blocked}, "
            f"wrong_key_blocked={wrong_key_blocked}, "
            f"same_suit_exact=True, "
            f"cross_suit_trust={alpha_rec.trust_score:.4f}->{imported_beta.trust_score:.4f}, "
            f"cross_suit_synergy={imported_beta.synergy_bonus:.4f}, "
            f"blindspots_preserved=100%, beta_first_reward={beta_step['step']['world_reward']:.3f}, leaks=0"
        )


if __name__ == "__main__":
    main()
