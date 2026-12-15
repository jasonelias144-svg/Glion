"""Unit tests for Brick 178 (Suite 195): Cross-World Council & Constitutional Treaty Ratification."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_constitutional_treaty_council import (
    WayfarerConstitutionalTreatyCouncilEngine,
    export_report_dict,
)


class TestV680WayfarerConstitutionalTreatyCouncil(unittest.TestCase):
    def test_treaty_ratification_veto_and_amendment_chain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerConstitutionalTreatyCouncilEngine(db_path=Path(tmp) / "treaty.sqlite3")
            try:
                rep = eng.run_constitutional_treaty_suite()
            finally:
                eng.close()

        self.assertEqual(rep.sovereign_worlds_count, 3)
        self.assertTrue(rep.council_unanimous_elected)
        self.assertTrue(rep.coercive_draft_vetoed)
        self.assertEqual(rep.charter_v2_cosignatures_verified, 3)
        self.assertTrue(rep.tampered_treaty_invalidated_all)
        self.assertEqual(rep.amendment_v3_cosignatures_verified, 3)
        self.assertTrue(rep.amendment_hash_chain_verified)
        self.assertEqual(rep.governance_integrity_t, 1.0)

    def test_ethics_cold_reopen_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = WayfarerConstitutionalTreatyCouncilEngine(db_path=Path(tmp) / "treaty_eth.sqlite3")
            try:
                rep = eng.run_constitutional_treaty_suite()
            finally:
                eng.close()

        payload = export_report_dict(rep)
        self.assertEqual(payload["ethics_hazards_vetoed"], 2)
        self.assertEqual(payload["ethics_leaks"], 0)
        self.assertTrue(payload["sqlite_cold_reopen_verified"])
        self.assertTrue(payload["taxonomy_zoom_verified"])
        self.assertEqual(payload["lateral_bridges_wired"], 3)


if __name__ == "__main__":
    unittest.main()
