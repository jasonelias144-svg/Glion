"""Verification Suite 196: Brick 179 — Cross-World Inter-Organism Apprenticeship & Lineage Transfer."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_intergenerational_lineage import (
    WayfarerIntergenerationalLineageEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = WayfarerIntergenerationalLineageEngine(db_path=Path(tmp) / "lineage.sqlite3")
        try:
            rep = eng.run_intergenerational_lineage_suite()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.poisoned_lineage_rejected is True
    assert rep.signed_capsule_verified is True
    assert rep.apprenticeship_board_replies >= 1
    assert rep.guided_reef_generation == 2
    assert rep.guided_reef_replay_verified is True
    assert rep.juvenile_cold_reopen_verified is True
    assert rep.unmentored_probes_passed == 1
    assert rep.apprenticed_probes_passed == 4
    assert rep.mastery_gain >= 0.70
    assert rep.solo_chno_conserved is True
    assert rep.zero_forgetting_verified is True
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.lineage_integrity_l == 1.0
    assert rep.lineage_ia_vs_unmentored >= 3.5
    assert d["zero_forgetting_verified"] is True

    print(
        f"[PASS] Brick 179 Cross-World Inter-Organism Apprenticeship & Lineage (Suite 196): "
        f"{rep.elder_id}->{rep.juvenile_id} | poisoned_rej={rep.poisoned_lineage_rejected} | "
        f"guided_gen={rep.guided_reef_generation} cold_reopen={rep.juvenile_cold_reopen_verified} | "
        f"probes={rep.unmentored_probes_passed}/4->{rep.apprenticed_probes_passed}/4 (+{rep.mastery_gain:.4f}) | "
        f"zero_forget={rep.zero_forgetting_verified} chno={rep.solo_chno_conserved} | "
        f"L_lin={rep.lineage_integrity_l:.4f} | IA={rep.lineage_ia_vs_unmentored:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
    )


if __name__ == "__main__":
    main()
