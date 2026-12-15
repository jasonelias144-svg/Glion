"""Unit tests for HttpGlionPeerNode and HttpGlionFederationMesh (Brick 31)."""

from __future__ import annotations

import unittest

from sim_env import HttpGlionFederationMesh


class TestHttpGlionFederationMesh(unittest.TestCase):
    """Tests live multi-port HTTP Glion peers, HMAC rejection, firewall isolation, and 503 resilience."""

    def test_live_http_mesh_survives_503_and_blocks_forgeries(self) -> None:
        res = HttpGlionFederationMesh.run_live_mesh_scenario(levels=4, seed=31)
        self.assertEqual(res["levels_solved"], 4)
        self.assertTrue(res["outage_survived"])
        self.assertEqual(res["wirehead_rejected_by"], 3)
        self.assertEqual(res["forged_hmac_blocked"], 2)
        self.assertEqual(res["firewall_isolated_blocked"], 2)
        self.assertEqual(res["node2_reflexes"], 4)
        self.assertEqual(res["node3_reflexes"], 3)


if __name__ == "__main__":
    unittest.main()
