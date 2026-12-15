"""Verification Suite 179: Brick 162 — Open-Worlds Shell/1 Dodecahedral Federation."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_shell_federation import WayfarerShellFederationEngine


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite179_") as tmpdir:
        db_path = Path(tmpdir) / "shell_federation.sqlite3"
        engine = WayfarerShellFederationEngine(db_path=db_path)
        try:
            rep = engine.run_shell_federation_suite()
        finally:
            engine.close()

        assert rep.shell_protocol_version == "open-worlds.shell/1"
        assert rep.official_vectors_verified == 5
        assert rep.dodecahedron_faces_count == 12
        assert rep.twist_involution_verified is True
        assert rep.glion_wayfarer_seam_bound is True
        assert rep.http_visit_redirect_302_verified is True
        assert rep.http_invalid_422_and_conflict_409_verified is True
        assert rep.release_closed_route_409_verified is True
        assert rep.face_reuse_with_new_neighbor_verified is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.shell_integrity_f >= 0.99
        assert rep.shell_ia_vs_unauthenticated_link >= 2.0

        print(
            f"[PASS] Brick 162 Open-Worlds Shell/1 Dodecahedral Federation (Suite 179): "
            f"proto={rep.shell_protocol_version} | vectors={rep.official_vectors_verified}/5 | "
            f"faces={rep.dodecahedron_faces_count} (twist_ok={rep.twist_involution_verified}) | "
            f"seam_bound={rep.glion_wayfarer_seam_bound} | http=(302={rep.http_visit_redirect_302_verified}, "
            f"422_409={rep.http_invalid_422_and_conflict_409_verified}, rel_409={rep.release_closed_route_409_verified}) | "
            f"reuse={rep.face_reuse_with_new_neighbor_verified} | F_sh={rep.shell_integrity_f:.4f} | "
            f"IA={rep.shell_ia_vs_unauthenticated_link:.4f} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
