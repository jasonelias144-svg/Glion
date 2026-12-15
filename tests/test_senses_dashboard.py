"""Unit tests for Glion v1.6.0 SensorySession, GET /senses, and CLI --mode senses."""

from __future__ import annotations

import json
import unittest
import urllib.request

from app import create_server
from sensory_io import SensorySession
from sim_env.cli_runner import ArenaCliRunner


class TestSensesDashboard(unittest.TestCase):
    def test_sensory_session_snapshot(self) -> None:
        snap = SensorySession.run_demo_snapshot()
        self.assertEqual(snap["cortices_active"], 7)
        self.assertEqual(snap["output_channels_verified"], 6)
        self.assertTrue(snap["all_outputs_deliberated"])
        self.assertEqual(snap["conflict_status"], "cross_modal_conflict")

    def test_live_senses_endpoint_and_cli(self) -> None:
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "senses"]), 0)
        srv = create_server(host="127.0.0.1", port=0)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/senses", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["model_name"], "Glion")
            self.assertEqual(data["senses"]["cortices_active"], 7)
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main()
