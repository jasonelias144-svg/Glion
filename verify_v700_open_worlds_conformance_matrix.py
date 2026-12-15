"""Verification Suite 199: Brick 182 — Cross-Protocol Open-Worlds Conformance Matrix."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.open_worlds_conformance_matrix import (
    OpenWorldsConformanceMatrixEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = OpenWorldsConformanceMatrixEngine(db_path=Path(tmp) / "conformance.sqlite3")
        try:
            rep = eng.run_conformance_matrix()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.protocols_verified_count == 5
    assert rep.wcp04_rfc8032_vectors_passed == 2
    assert rep.wcp04_weak_torsion_rejected is True
    assert rep.wcp04_allow_nan_false_enforced is True
    assert rep.shell1_official_vectors_passed == 5
    assert rep.shell1_live_302_and_422_verified is True
    assert rep.admin_cabin_403_200_409_verified is True
    assert rep.world_visits_replay_and_chno_verified is True
    assert rep.observed_edition_verify_py_verified is True
    assert rep.certificate_ed25519_verified is True
    assert rep.certificate_tamper_rejected is True
    assert len(rep.certificate_sha256_short) == 16
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.conformance_integrity_k == 1.0
    assert rep.conformance_ia_vs_single_layer == 5.0
    assert d["protocols_verified_count"] == 5

    print(
        f"[PASS] Brick 182 Cross-Protocol Open-Worlds Conformance Matrix (Suite 199): "
        f"protocols={rep.protocols_verified_count}/5 (wcp04={rep.wcp04_rfc8032_vectors_passed}/2, "
        f"shell1={rep.shell1_official_vectors_passed}/5, cabin={rep.admin_cabin_403_200_409_verified}, "
        f"visits={rep.world_visits_replay_and_chno_verified}, verify_py={rep.observed_edition_verify_py_verified}) | "
        f"cert_ed25519={rep.certificate_ed25519_verified} sha={rep.certificate_sha256_short} | "
        f"K_conf={rep.conformance_integrity_k:.4f} | IA={rep.conformance_ia_vs_single_layer:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
    )


if __name__ == "__main__":
    main()
