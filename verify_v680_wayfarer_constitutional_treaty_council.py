"""Verification Suite 195: Brick 178 — Cross-World Council Governance & Constitutional Treaty Ratification."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_constitutional_treaty_council import (
    WayfarerConstitutionalTreatyCouncilEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = WayfarerConstitutionalTreatyCouncilEngine(db_path=Path(tmp) / "treaty_council.sqlite3")
        try:
            rep = eng.run_constitutional_treaty_suite()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.sovereign_worlds_count == 3
    assert rep.council_unanimous_elected is True
    assert rep.coercive_draft_vetoed is True
    assert rep.charter_v2_cosignatures_verified == 3
    assert rep.tampered_treaty_invalidated_all is True
    assert rep.amendment_v3_cosignatures_verified == 3
    assert rep.amendment_hash_chain_verified is True
    assert len(rep.charter_v3_sha256_short) == 16
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.governance_integrity_t == 1.0
    assert rep.governance_ia_vs_majority_rule >= 3.0
    assert d["amendment_hash_chain_verified"] is True

    print(
        f"[PASS] Brick 178 Cross-World Constitutional Treaty Council (Suite 195): "
        f"worlds={rep.sovereign_worlds_count} chair_elected={rep.council_unanimous_elected} | "
        f"coercive_vetoed={rep.coercive_draft_vetoed} | v2_cosigs={rep.charter_v2_cosignatures_verified}/3 | "
        f"tamper_inv={rep.tampered_treaty_invalidated_all} | v3_cosigs={rep.amendment_v3_cosignatures_verified}/3 "
        f"chain={rep.amendment_hash_chain_verified} sha={rep.charter_v3_sha256_short} | "
        f"T_gov={rep.governance_integrity_t:.4f} | IA={rep.governance_ia_vs_majority_rule:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
    )


if __name__ == "__main__":
    main()
