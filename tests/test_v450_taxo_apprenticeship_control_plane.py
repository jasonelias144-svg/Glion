"""Unit tests for Brick 113: Glion v4.5.0 Taxonomogenesis & Intergenerational Apprenticeship Control Plane & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import AutonomousTaxonomogenesisEngine, IntergenerationalApprenticeshipEngine
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV450TaxoApprenticeshipControlPlane(unittest.TestCase):
    def test_v450_taxo_and_apprenticeship_endpoints_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            taxonomogenesis_summary=AutonomousTaxonomogenesisEngine.run_demo_snapshot(),
            apprenticeship_summary=IntergenerationalApprenticeshipEngine.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/taxonomogenesis", timeout=5) as resp:
                t_data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(t_data["taxonomogenesis"]["final_taxonomy_nodes"], 28)

            with urllib.request.urlopen(f"{url}/apprenticeship", timeout=5) as resp:
                a_data = json.loads(resp.read().decode("utf-8"))
            self.assertTrue(a_data["apprenticeship"]["apprentice_surpassed_mentor"])

            req_a = urllib.request.Request(
                f"{url}/apprenticeship/run",
                data=json.dumps({"session_id": "ut_app"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_a, timeout=15) as resp:
                a_live = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(a_live["apprenticeship"]["gen2_final_library_nodes"], 29)
            self.assertEqual(a_live["apprenticeship"]["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "taxonomogenesis"]), 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "apprenticeship"]), 0)


if __name__ == "__main__":
    unittest.main()
