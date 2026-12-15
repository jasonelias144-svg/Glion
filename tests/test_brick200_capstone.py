"""Unit tests for Brick 200 (Suite 217): Glion v7.4.0 Live HTTP Mycorrhizal Federation Capstone."""
from __future__ import annotations

import unittest
from pathlib import Path

from sim_env.glion_brick200_capstone import Brick200CapstoneEngine


class TestBrick200Capstone(unittest.TestCase):
    def test_live_http_mycorrhizal_federation_and_audit(self) -> None:
        repo = Path(__file__).resolve().parent.parent
        rep = Brick200CapstoneEngine.run_capstone(repo, seeds=(7, 19))
        self.assertTrue(rep.http_health_ok)
        self.assertEqual(rep.http_exchanges_ok, 8)
        self.assertEqual(rep.http_403_parasites, 2)
        self.assertEqual(rep.http_403_safety_vetoes, 2)
        self.assertGreaterEqual(rep.http_glion_transfer_uplift, 0.30)
        self.assertGreaterEqual(rep.http_neuromod_transfer_uplift, 0.20)
        self.assertGreaterEqual(rep.joint_50pct_catastrophe_cosine, 0.99)
        self.assertTrue(rep.wayfarer_conservation_ok)
        self.assertTrue(rep.wayfarer_cold_replay_ok)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertTrue(rep.repo_audit["zero_external_deps"])
        self.assertTrue(rep.repo_audit["version_9_5_0"])
        self.assertTrue(rep.repo_audit["cc0_license"])


if __name__ == "__main__":
    unittest.main()
