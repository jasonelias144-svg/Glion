"""Verification Suite 173: Brick 156 — Open-Worlds WCP/0.4 World Interface & Multiverse Adapter."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.open_worlds_wcp_adapter import (
    PROTOCOL_VERSION,
    OpenWorldsWcpAdapterEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite173_") as tmpdir:
        db_path = Path(tmpdir) / "open_worlds_wcp.sqlite3"
        engine = OpenWorldsWcpAdapterEngine(db_path=db_path)
        try:
            rep = engine.run_wcp_multiverse_suite()
        finally:
            engine.close()

        assert rep.protocol_version == PROTOCOL_VERSION == "WCP/0.4"
        assert rep.worlds_wrapped == 4
        assert rep.worlds_wcp_conformant == 4
        assert rep.journey_worlds_visited == 4
        assert rep.passport_stamps_collected == 12
        assert rep.passport_offline_verified is True
        assert rep.security_attacks_blocked == 20
        assert rep.unconditional_exit_verified is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.wcp_integrity_i >= 0.99
        assert rep.wcp_ia_vs_unsigned_wrapper >= 2.0

        print(
            f"[PASS] Brick 156 Open-Worlds WCP/0.4 Adapter (Suite 173): "
            f"protocol={rep.protocol_version} | worlds={rep.worlds_wcp_conformant}/{rep.worlds_wrapped} | "
            f"journey={rep.journey_worlds_visited}/4 (stamps={rep.passport_stamps_collected}, "
            f"offline_ok={rep.passport_offline_verified}) | attacks_blocked={rep.security_attacks_blocked} | "
            f"exit_ok={rep.unconditional_exit_verified} | I_wcp={rep.wcp_integrity_i:.4f} | "
            f"IA={rep.wcp_ia_vs_unsigned_wrapper:.4f} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
