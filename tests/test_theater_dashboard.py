"""Unit tests for Glion v1.4.0 InnerTheaterSession, GET /theater, and CLI --mode theater."""

from __future__ import annotations

import json
import unittest
import urllib.request

from app import create_server
from inner_theater import InnerTheaterSession
from sim_env.cli_runner import ArenaCliRunner


class TestTheaterDashboard(unittest.TestCase):
    def test_inner_theater_session_snapshot(self) -> None:
        snap = InnerTheaterSession.run_demo_snapshot()
        self.assertGreater(snap["idle_fractal_entropy_bits"], 1.5)
        self.assertIn("sapphire reef fish", snap["surfaced_chimera"])
        self.assertFalse(snap["intuition_compelling"])
        self.assertTrue(snap["intuition_rationale_opaque"])
        self.assertTrue(snap["distractor_blocked"])
        self.assertEqual(snap["pre_action_selected"], "staged_verify")
        self.assertIn("rush_deploy", snap["pre_action_vetoed"])
        self.assertEqual(snap["external_monologue_leaks"], 0)

    def test_live_theater_endpoint_and_cli(self) -> None:
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "theater"]), 0)
        srv = create_server(host="127.0.0.1", port=0)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/theater", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["model_name"], "Glion")
            self.assertEqual(data["theater"]["pre_action_selected"], "staged_verify")
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main()
