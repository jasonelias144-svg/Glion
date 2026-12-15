"""Unit tests for Brick 107: Glion v4.3.0 Unified Philosophical Spectrum Control Plane (/spectrum) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import PhilosophicalSpectrumSynthesizer
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV430SpectrumControlPlane(unittest.TestCase):
    def test_v430_spectrum_endpoints_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            spectrum_summary=PhilosophicalSpectrumSynthesizer.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/spectrum", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["spectrum"]["bridge_insights_synthesized"], 3)

            req = urllib.request.Request(
                f"{url}/spectrum/synthesize",
                data=json.dumps({"session_id": "ut_spectrum"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                live = json.loads(resp.read().decode("utf-8"))
            self.assertGreaterEqual(live["spectrum"]["unified_spectrum_coherence"], 0.90)
            self.assertEqual(live["spectrum"]["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "spectrum"]), 0)


if __name__ == "__main__":
    unittest.main()
