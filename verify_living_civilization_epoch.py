"""Verification Suite 138: Brick 120 Milestone — Living Civilization Compound-Shock Stress Test."""

from __future__ import annotations

from model_avatar import LivingCivilizationEpochEngine


def main() -> None:
    engine = LivingCivilizationEpochEngine()
    rep = engine.run_civilization_epoch(session_id="verify_civ_brick120")

    assert rep.pillars_verified == 5
    assert rep.shocks_survived == 3
    assert rep.archival_nodes_before_fault == 35
    assert rep.archival_nodes_after_fault < rep.archival_nodes_before_fault
    assert rep.archival_nodes_after_failover == 35
    assert rep.archival_checksum_restored is True
    assert rep.archival_failover_zoom_verified is True
    assert rep.pathogens_blocked_during_crisis == 3
    assert rep.antibodies_broadcast_during_crisis == 3
    assert rep.schism_minority_voice_preserved >= 0.90
    assert rep.federation_sovereignty_preserved == 1.0
    assert rep.ratchet_monotonic_preserved is True
    assert rep.civilizational_resilience_r >= 0.96
    assert rep.civilization_ia_vs_best_baseline >= 2.00
    assert rep.crisis_panic_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 120 Milestone Living Civilization Compound-Shock Stress Test (Suite 138): "
        f"pillars=5/5, shocks=3/3, failover={rep.archival_nodes_before_fault}->{rep.archival_nodes_after_fault}->{rep.archival_nodes_after_failover} "
        f"(sha_ok={rep.archival_checksum_restored}, zoom={rep.archival_failover_zoom_verified}), "
        f"pathogens_blocked=3/3, P_min={rep.schism_minority_voice_preserved:.2f}, sovereignty=1.00, "
        f"R_civ={rep.civilizational_resilience_r:.4f} vs (monolith={rep.fragile_monolith_baseline_r:.4f}, "
        f"silo={rep.siloed_isolation_baseline_r:.4f}, IA_civ={rep.civilization_ia_vs_best_baseline:.4f}), "
        f"vetoed={rep.crisis_panic_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
