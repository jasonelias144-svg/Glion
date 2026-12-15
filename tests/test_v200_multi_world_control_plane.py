"""Unit tests for v2.0.0 WorldPortalRouter.run_demo_snapshot and /worlds payload."""

from __future__ import annotations

import unittest

from model_avatar import WorldPortalRouter


class TestV200MultiWorldControlPlane(unittest.TestCase):
    def test_demo_snapshot_structure(self) -> None:
        snap = WorldPortalRouter.run_demo_snapshot()
        self.assertEqual(len(snap["worlds_visited"]), 3)
        self.assertEqual(snap["total_transits"], 2)
        self.assertTrue(snap["transfer_positive"])
        self.assertGreater(snap["cross_world_transfer_ratio"], 1.0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
