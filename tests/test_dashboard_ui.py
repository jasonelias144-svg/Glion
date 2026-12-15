"""Unit tests for the live HTML5 Operator Dashboard mounted on ControlPlaneServer."""

from __future__ import annotations

import unittest
import urllib.request

from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestDashboardUi(unittest.TestCase):
    def test_root_serves_html_dashboard_with_control_endpoints(self) -> None:
        srv = ControlPlaneServer(ArenaCliRunner.build_default_bridge())
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/", timeout=10.0) as resp:
                self.assertEqual(resp.status, 200)
                self.assertIn("text/html", resp.headers.get("Content-Type", ""))
                html = resp.read().decode("utf-8")
                self.assertIn("Chem-Lang Order-n Live Operator Dashboard", html)
                self.assertIn("/challenge", html)
                self.assertIn("/checkpoint", html)
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main()
