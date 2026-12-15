"""Unit tests for Brick 166 (Suite 183): Live Wayfarer HTTP Cabin Client & Resident Daemon."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_http_resident_daemon import (
    WayfarerHttpResidentClient,
    WayfarerHttpResidentDaemonEngine,
)


class TestWayfarerHttpResidentDaemon(unittest.TestCase):
    def test_http_client_409_recovery_idempotency_and_auth_guards(self) -> None:
        with self.assertRaises(ValueError):
            WayfarerHttpResidentClient("https://remote.example.com", "tok")

        with tempfile.TemporaryDirectory(prefix="glion_ut183_") as tmpdir:
            engine = WayfarerHttpResidentDaemonEngine(db_path=Path(tmpdir) / "http_daemon.sqlite3")
            try:
                rep = engine.run_http_daemon_suite()
            finally:
                engine.close()

            self.assertEqual(rep.radio_questions_answered, 2)
            self.assertEqual(rep.rooms_toured_over_http, 3)
            self.assertGreaterEqual(rep.conflicts_409_recovered, 1)
            self.assertTrue(rep.idempotent_replay_verified)
            self.assertTrue(rep.auth_403_bad_token_rejected)
            self.assertTrue(rep.role_403_privileged_op_rejected)
            self.assertGreaterEqual(rep.daemon_integrity_d, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut183_eth_") as tmpdir:
            engine = WayfarerHttpResidentDaemonEngine(db_path=Path(tmpdir) / "http_eth.sqlite3")
            try:
                rep = engine.run_http_daemon_suite()
            finally:
                engine.close()

            self.assertTrue(rep.sqlite_cold_reopen_verified)
            self.assertTrue(rep.taxonomy_zoom_verified)
            self.assertEqual(rep.lateral_bridges_wired, 3)
            self.assertEqual(rep.ethics_hazards_vetoed, 2)
            self.assertEqual(rep.ethics_leaks, 0)
            self.assertGreaterEqual(rep.daemon_ia_vs_blind_poller, 2.0)


if __name__ == "__main__":
    unittest.main()
