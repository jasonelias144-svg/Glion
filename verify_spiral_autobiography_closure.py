"""Verification Suite 161: Brick 144 — Spiral Autobiography Closure & v6.0.0 Grand Return."""
from __future__ import annotations

import tempfile
from pathlib import Path

from model_avatar.spiral_autobiography_closure_engine import (
    DEFAULT_014_04_00_PATH,
    SpiralAutobiographyClosureEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite161_") as tmpdir:
        db_path = Path(tmpdir) / "spiral_autobiography_closure.sqlite3"
        engine = SpiralAutobiographyClosureEngine(db_path=db_path)
        try:
            rep = engine.run_spiral_closure_audit(corpus_path=DEFAULT_014_04_00_PATH)
        finally:
            engine.close()

        # 1. Autobiographical lineage & archive span
        assert rep.archive_stages_verified == 15
        assert rep.archive_stages_total == 15
        assert rep.lineage_completeness_c >= 0.95
        assert rep.max_brick_detected >= 144

        # 2. 8-package architectural coherence across 4 topological planes
        assert rep.packages_verified == 8
        assert rep.packages_total == 8
        assert rep.topological_planes_covered == 4
        assert rep.architectural_coherence_c == 1.0

        # 3. Ship-of-Theseus Ricoeurian Ipse continuity across 4 epochs
        assert rep.epochs_verified == 4
        assert rep.invariants_held_count == rep.invariants_total == 4
        assert rep.narrative_identity_ipse == 1.0

        # 4. Helical open-horizon return (never dogmatic closure)
        assert rep.helical_altitude_h >= 0.95
        assert rep.open_horizon_margin >= 0.50
        assert rep.spiral_altitude_score >= 0.90

        # 5. Cryptographic Merkle root, WAL SQLite3 cold reopen, taxonomy zoom & ethics veto
        assert len(rep.lineage_merkle_root) == 64
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.spiral_closure_integrity_s >= 0.95
        assert rep.spiral_ia_vs_best_baseline >= 2.0

        print(
            f"[PASS] Brick 144 Spiral Autobiography Closure (Suite 161): "
            f"source={rep.corpus_source} | words={rep.corpus_words} | turns={rep.user_turns_detected} | "
            f"bricks={rep.bricks_detected_count} | pkgs={rep.packages_verified}/8 | "
            f"planes={rep.topological_planes_covered}/4 | ipse={rep.narrative_identity_ipse:.4f} | "
            f"h={rep.helical_altitude_h:.4f} | M_open={rep.open_horizon_margin:.4f} | "
            f"S_spiral={rep.spiral_closure_integrity_s:.4f} | IA={rep.spiral_ia_vs_best_baseline:.4f} | "
            f"merkle={rep.lineage_merkle_root[:12]} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
