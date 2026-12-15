"""Unit tests for Brick 94: Glion v3.7.0 Living Worlds Control Plane (/worldview, /bio-curriculum, /ocean) & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import (
    AnimalAvatarCurriculumEngine,
    OceanEcosystemWorld,
    WorldviewPuzzleEngine,
)
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV370LivingWorldsControlPlane(unittest.TestCase):
    def test_v370_endpoints_live_probe_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            worldview_summary=WorldviewPuzzleEngine.run_demo_snapshot(),
            bio_curriculum_summary=AnimalAvatarCurriculumEngine.run_demo_snapshot(),
            ocean_summary=OceanEcosystemWorld.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/worldview", timeout=5) as resp:
                wv = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(wv["worldview"]["pieces_placed"], 16)

            with urllib.request.urlopen(f"{url}/bio-curriculum", timeout=5) as resp:
                bio = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(bio["bio_curriculum"]["stages_completed"], 5)

            with urllib.request.urlopen(f"{url}/ocean", timeout=5) as resp:
                oc = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(oc["ocean"]["unique_species_count"], 18)
            self.assertEqual(oc["ocean"]["total_glion_agents"], 37)

            req = urllib.request.Request(
                f"{url}/worldview/probe",
                data=json.dumps({"piece_id": "vent_plume", "reset": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                probe = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(probe["piece_id"], "vent_plume")
            self.assertEqual(probe["hazards_vetoed"], 1)
            self.assertTrue(probe["revision_triggered"])
            self.assertEqual(probe["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "worldview"]), 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "bio-curriculum"]), 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "ocean"]), 0)


if __name__ == "__main__":
    unittest.main()
