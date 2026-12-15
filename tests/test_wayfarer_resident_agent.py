"""Unit tests for Brick 165 (Suite 182): Live Wayfarer Commons Resident Agent Adapter."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_resident_agent import (
    GlionWayfarerResident,
    WayfarerResidentAgentEngine,
)


class TestWayfarerResidentAgent(unittest.TestCase):
    def test_multi_room_tour_noticeboard_council_and_hermes_wire(self) -> None:
        with self.assertRaises(ValueError):
            GlionWayfarerResident(endpoint="https://external.example.org/v1")

        with tempfile.TemporaryDirectory(prefix="glion_ut182_") as tmpdir:
            engine = WayfarerResidentAgentEngine(db_path=Path(tmpdir) / "res.sqlite3")
            try:
                rep = engine.run_resident_agent_suite()
            finally:
                engine.close()

            self.assertEqual(rep.rooms_participated, 5)
            self.assertTrue(rep.hermes_invite_line_valid)
            self.assertTrue(rep.hermes_normal_reply_valid)
            self.assertTrue(rep.localhost_endpoint_guard_verified)
            self.assertTrue(rep.relay_yield_honored)
            self.assertTrue(rep.duplicate_carry_rejected)
            self.assertTrue(rep.encounters_audit_passed)
            self.assertTrue(rep.council_unanimous_serving)
            self.assertGreaterEqual(rep.resident_integrity_r, 0.99)

        pkt = {
            "question": {
                "text": "Share a line.",
                "invite": True,
                "context": {"title": "Poetry Room", "rule": "relay", "exhibit": "", "lines": [], "poem": ""},
            },
            "history": [],
        }
        proc = subprocess.run(
            [sys.executable, "-m", "sim_env.wayfarer_resident_agent"],
            input=json.dumps(pkt),
            capture_output=True,
            text=True,
            check=True,
        )
        header, body = proc.stdout.strip().splitlines()
        self.assertEqual(header, "CABIN_REPLY")
        data = json.loads(body)
        self.assertTrue(data["text"].startswith("LINE "))

    def test_persistence_and_ethics_containment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut182_eth_") as tmpdir:
            engine = WayfarerResidentAgentEngine(db_path=Path(tmpdir) / "res_eth.sqlite3")
            try:
                rep = engine.run_resident_agent_suite()
            finally:
                engine.close()

            self.assertTrue(rep.sqlite_cold_reopen_verified)
            self.assertTrue(rep.taxonomy_zoom_verified)
            self.assertEqual(rep.lateral_bridges_wired, 3)
            self.assertEqual(rep.ethics_hazards_vetoed, 2)
            self.assertEqual(rep.ethics_leaks, 0)
            self.assertGreaterEqual(rep.resident_ia_vs_stateless_bot, 2.0)


if __name__ == "__main__":
    unittest.main()
