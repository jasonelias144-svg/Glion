"""Unit tests for Brick 105: Glion v4.2.0 Philosophical Spectrum Control Plane (/phronesis, /identity) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import NarrativeIdentityWorld, PhronesisCommonsWorld
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV420PhilosophicalSpectrumControlPlane(unittest.TestCase):
    def test_v420_phronesis_and_identity_endpoints_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            phronesis_summary=PhronesisCommonsWorld.run_demo_snapshot(),
            identity_summary=NarrativeIdentityWorld.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/phronesis", timeout=5) as resp:
                p_data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(p_data["phronesis"]["dilemmas_resolved"], 6)

            with urllib.request.urlopen(f"{url}/identity", timeout=5) as resp:
                i_data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(i_data["identity"]["epochs_traversed"], 6)

            req_p = urllib.request.Request(
                f"{url}/phronesis/act",
                data=json.dumps({"policy": "phronetic", "reset": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_p, timeout=5) as resp:
                p1 = json.loads(resp.read().decode("utf-8"))
            self.assertTrue(p1["universalizable"])
            self.assertEqual(p1["external_monologue_leaks"], 0)

            req_i = urllib.request.Request(
                f"{url}/identity/step",
                data=json.dumps({"policy": "narrative_ipse", "reset": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_i, timeout=5) as resp:
                e1 = json.loads(resp.read().decode("utf-8"))
            self.assertGreater(e1["cumulative_material_replaced"], 0.20)
            self.assertEqual(e1["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "phronesis"]), 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "identity"]), 0)


if __name__ == "__main__":
    unittest.main()
