"""Unit tests for Brick 110: Glion v4.4.0 Knowledge Library & Multi-Glion Symposium Control Plane & CLI."""

from __future__ import annotations

import json
import unittest
import urllib.request

from model_avatar import KnowledgeTaxonomyLibrary, PhilosophicalSymposiumWorld
from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


class TestV440LibrarySymposiumControlPlane(unittest.TestCase):
    def test_v440_library_and_symposium_endpoints_and_cli(self) -> None:
        server = ControlPlaneServer(
            ArenaCliRunner.build_default_bridge(),
            port=0,
            library_summary=KnowledgeTaxonomyLibrary.run_demo_snapshot(),
            symposium_summary=PhilosophicalSymposiumWorld.run_demo_snapshot(),
        )
        url = server.start()
        try:
            with urllib.request.urlopen(f"{url}/library", timeout=5) as resp:
                l_data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(l_data["library"]["total_taxonomy_nodes"], 25)

            with urllib.request.urlopen(f"{url}/symposium", timeout=5) as resp:
                s_data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(s_data["symposium"]["participant_count"], 4)

            req_z = urllib.request.Request(
                f"{url}/library/zoom",
                data=json.dumps({"node_id": "library_root"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_z, timeout=5) as resp:
                z = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(len(z["children"]), 4)

            req_s = urllib.request.Request(
                f"{url}/symposium/run",
                data=json.dumps({"session_id": "ut_symp"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_s, timeout=15) as resp:
                s_live = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(s_live["symposium"]["library_citations_verified"], 6)
            self.assertEqual(s_live["symposium"]["external_monologue_leaks"], 0)
        finally:
            server.stop()

        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "library"]), 0)
        self.assertEqual(ArenaCliRunner.run_cli(["--mode", "symposium"]), 0)


if __name__ == "__main__":
    unittest.main()
