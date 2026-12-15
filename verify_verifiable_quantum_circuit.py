"""Verification Suite 153: Brick 136 — 013_Quantum_AI (Clifford+T Unitary Verification, Walsh-Hadamard Duality & 17-File Catalog)."""

from __future__ import annotations

from model_avatar import VerifiableQuantumCircuitEngine


def main() -> None:
    engine = VerifiableQuantumCircuitEngine()
    try:
        rep = engine.run_quantum_compilation_session(session_id="verify_quantum_brick136")
    finally:
        engine.close()

    assert rep.unitary_checks_passed == 4
    assert rep.unitary_checks_total == 4
    assert rep.max_unitary_proj_distance < 1e-12
    assert rep.total_verified_t_count == 3
    assert rep.walsh_hadamard_passed is True
    assert rep.walsh_parseval_error < 1e-12
    assert rep.walsh_involution_error < 1e-12
    assert rep.utility_u_quantum >= 0.99
    assert rep.quantum_ia_vs_best_baseline >= 2.05
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_quantum_verified is True
    assert rep.quantum_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    if rep.used_real_files:
        assert rep.stage_013_files_cataloged == 17

    print(
        f"[PASS] Brick 136 Verifiable Quantum Circuit Compilation (Suite 153): "
        f"real={rep.used_real_files} (anchor_words={rep.anchor_words_ingested}, "
        f"stage013_files={rep.stage_013_files_cataloged}, stage013_MB={rep.stage_013_total_bytes / (1024 * 1024):.2f}), "
        f"unitary={rep.unitary_checks_passed}/{rep.unitary_checks_total} (max_d={rep.max_unitary_proj_distance:.1e}, T={rep.total_verified_t_count}), "
        f"fwht={rep.walsh_hadamard_passed} (parseval={rep.walsh_parseval_error:.1e}, inv={rep.walsh_involution_error:.1e}), "
        f"U_q={rep.utility_u_quantum:.4f} vs (blackbox={rep.unverified_blackbox_baseline_u:.4f}, "
        f"t_bloat={rep.unoptimized_t_bloat_baseline_u:.4f}, IA_q={rep.quantum_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_quantum_verified}, "
        f"vetoed={rep.quantum_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
