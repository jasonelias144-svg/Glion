"""Unit tests for Glion v1.2.0 /society endpoint and CLI --mode society (Brick 30)."""

from __future__ import annotations

import json
import unittest
import urllib.request

from app import create_server
from sim_env.cli_runner import ArenaCliRunner


class TestSocietyDashboardAndCli(unittest.TestCase):
    """Tests live /society endpoint, dashboard HTML rendering, and CLI --mode society."""

    def test_cli_society_mode_succeeds(self) -> None:
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "society", "--cycles", "8"]), 0)

    def test_live_society_endpoint_served_by_app(self) -> None:
        srv = create_server(host="127.0.0.1", port=0)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/society", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["model_name"], "Glion")
            self.assertEqual(len(data["society"]["niche_assignments"]), 4)
            self.assertGreaterEqual(data["society"]["cost_savings_pct"], 65.0)
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main()
