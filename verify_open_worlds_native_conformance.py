"""Verification Suite 175: Brick 158 — Native RFC 8032 Ed25519 WCP/0.4 Conformance."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.open_worlds_native_conformance import (
    OpenWorldsNativeEd25519ConformanceEngine,
)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="glion_suite175_") as tmpdir:
        db_path = Path(tmpdir) / "native_ed25519.sqlite3"
        engine = OpenWorldsNativeEd25519ConformanceEngine(db_path=db_path)
        try:
            rep = engine.run_native_conformance_suite()
        finally:
            engine.close()

        assert rep.rfc8032_test_vectors_passed == 2
        assert rep.weak_torsion_key_rejected is True
        assert rep.worlds_ed25519_conformant == 4
        assert rep.worlds_total == 4
        assert rep.asymmetric_passport_stamps == 12
        assert rep.asymmetric_passport_verified is True
        assert rep.ed25519_succession_verified is True
        assert rep.tampered_signature_rejected is True
        assert rep.sqlite_cold_reopen_verified is True
        assert rep.taxonomy_zoom_verified is True
        assert rep.lateral_bridges_wired == 3
        assert rep.ethics_hazards_vetoed == 2
        assert rep.ethics_leaks == 0
        assert rep.native_ed25519_integrity_n >= 0.99
        assert rep.native_ia_vs_shared_secret >= 2.0

        print(
            f"[PASS] Brick 158 Native RFC 8032 Ed25519 WCP/0.4 Conformance (Suite 175): "
            f"rfc8032={rep.rfc8032_test_vectors_passed}/2 (weak_rej={rep.weak_torsion_key_rejected}) | "
            f"worlds={rep.worlds_ed25519_conformant}/{rep.worlds_total} | "
            f"passport=(stamps={rep.asymmetric_passport_stamps}, offline_ok={rep.asymmetric_passport_verified}, "
            f"succ_ok={rep.ed25519_succession_verified}, tamper_rej={rep.tampered_signature_rejected}) | "
            f"N_ed={rep.native_ed25519_integrity_n:.4f} | IA={rep.native_ia_vs_shared_secret:.4f} | "
            f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
        )


if __name__ == "__main__":
    main()
