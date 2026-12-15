"""Unit tests for v2.4.0 /exo-mind Unified Creative Exo-Mind demo snapshot."""

from __future__ import annotations

import unittest

from model_avatar import CreativeExoMindSession


class TestV240ExoMindControlPlane(unittest.TestCase):
    def test_exo_mind_snapshot_clean(self) -> None:
        snap = CreativeExoMindSession.run_demo_snapshot()
        self.assertEqual(snap["total_cycles"], 4)
        self.assertEqual(snap["verified_creations"], 4)
        self.assertEqual(list(snap["exo_depths_used"]), [2, 2, 3, 3])
        self.assertEqual(snap["total_sandbox_expanded"], 24)
        self.assertEqual(snap["total_sandbox_tossed"], 16)
        self.assertEqual(snap["total_sandbox_archived"], 4)
        self.assertEqual(snap["total_rewrites"], 8)
        self.assertTrue(snap["sustained_non_zero_hunger"])
        self.assertEqual(snap["noise_traps_vetoed"], 2)
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
