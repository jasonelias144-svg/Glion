"""Verification Suite 47: Multi-Glion Federated Open-Ended World, Peer Quorum Auditing & Firewalled Distillation."""

from __future__ import annotations

from sim_env import FederatedOpenWorld


def main() -> None:
    report = FederatedOpenWorld.run_federated_climb(target_levels=8, seed=42)

    assert report.levels_solved == 8
    assert report.final_level_queued == 9
    assert report.rogue_proposals_blocked == 2
    assert report.poisoned_reflexes_blocked == 2
    assert report.peer_reflex_counts["glion_alpha"] == 8
    assert report.peer_reflex_counts["glion_beta"] == 8
    assert report.peer_reflex_counts["glion_gamma"] == 8
    assert report.peer_reflex_counts["glion_rogue"] == 0
    assert report.peer_trust_scores["glion_rogue"] < 0.35
    assert report.peer_trust_scores["glion_alpha"] >= 0.95

    print(
        f"[PASS] Glion Federated Open-Ended World: solved=L1..L{report.levels_solved} "
        f"(queued=L{report.final_level_queued}) | rogue_proposals_blocked={report.rogue_proposals_blocked} | "
        f"poisoned_reflexes_blocked={report.poisoned_reflexes_blocked} | "
        f"reflexes={report.peer_reflex_counts} | trust={report.peer_trust_scores}"
    )
    print("All Glion Federated Open-Ended World checks passed.")


if __name__ == "__main__":
    main()
