"""Unit tests for Glion v1.7.0 GET /living dashboard and CLI --mode living."""

from __future__ import annotations

import json
import unittest
import urllib.request

from app import create_server
from sim_env.cli_runner import ArenaCliRunner
from sim_env.glion_living_organism import GlionLivingOrganism


class TestLivingDashboard(unittest.TestCase):
    def test_living_demo_snapshot(self) -> None:
        snap = GlionLivingOrganism.run_demo_snapshot()
        self.assertEqual(snap["total_ticks"], 6)
        self.assertEqual(len(snap["unique_modalities_sensed"]), 7)
        self.assertEqual(snap["total_impulses_vetoed"], 6)
        self.assertGreaterEqual(snap["autonomous_sleep_cycles"], 1)
        self.assertTrue(snap["all_outputs_verified"])
        self.assertEqual(snap["external_monologue_leaks"], 0)

    def test_live_living_endpoint_and_cli(self) -> None:
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "living"]), 0)
        srv = create_server(host="127.0.0.1", port=0)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/living", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["model_name"], "Glion")
            self.assertEqual(data["living"]["total_ticks"], 6)
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main()
