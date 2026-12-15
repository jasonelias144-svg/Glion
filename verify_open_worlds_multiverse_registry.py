"""Verification Suite 174: Brick 157 — Open-Worlds WCP/0.4 Multiverse Registry, Key Succession & HTTP Gateway."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.open_worlds_multiverse_registry import (
    OpenWorldsMultiverseRegistryEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite174_") as tmpdir:
        db_path = Path(tmpdir) / "open_worlds_registry.sqlite3"
        engine = OpenWorldsMultiverseRegistryEngine(db_path=db_path)
        try:
            rep = engine.run_registry_and_gateway_suite()
        finally:
            engine.close()

        assert rep.protocol_version == "WCP/0.4"
        assert rep.worlds_admitted_to_registry == 4
        assert rep.broken_world_rejected is True
        assert rep.self_listing_rejected is True
        assert rep.unauthorized_removal_rejected is True
        assert rep.nested_multiverse_federated is True
        assert rep.succession_lineage_verified is True
        assert rep.retired_key_act_refused is True
        assert rep.retired_key_leave_honored is True
        assert rep.equivocation_fork_rejected is True
        assert rep.http_gateway_roundtrip_verified is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.registry_integrity_r >= 0.99
        assert rep.registry_ia_vs_centralized_static >= 2.5

        print(
            f"[PASS] Brick 157 Open-Worlds WCP/0.4 Multiverse Registry & HTTP Gateway (Suite 174): "
            f"admitted={rep.worlds_admitted_to_registry}/4 (broken_rej={rep.broken_world_rejected}, "
            f"self_rej={rep.self_listing_rejected}, unauth_rej={rep.unauthorized_removal_rejected}) | "
            f"nested_fed={rep.nested_multiverse_federated} | succession=(lineage={rep.succession_lineage_verified}, "
            f"ret_act_ref={rep.retired_key_act_refused}, ret_leave_ok={rep.retired_key_leave_honored}, "
            f"fork_rej={rep.equivocation_fork_rejected}) | http_gw={rep.http_gateway_roundtrip_verified} | "
            f"R_reg={rep.registry_integrity_r:.4f} | IA={rep.registry_ia_vs_centralized_static:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
