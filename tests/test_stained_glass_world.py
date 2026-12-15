"""Unit test for StainedGlassSphereWorld (Brick 87)."""

from __future__ import annotations

import unittest

from model_avatar import StainedGlassSphereWorld


class TestStainedGlassSphereWorld(unittest.TestCase):
    def test_rolling_sphere_tetrahedron_projection_and_channels(self) -> None:
        rep = StainedGlassSphereWorld().run_embodied_tour()
        self.assertEqual(len(set(rep.rooms_visited)), 5)
        self.assertGreater(rep.total_travel_distance, 35.0)
        self.assertGreaterEqual(rep.distinct_projections_emitted, 4)
        self.assertEqual(set(rep.channels_exercised), {"chat_text", "document_text", "code_sandbox", "audio", "visual"})
        self.assertTrue(rep.code_sandbox_passed)
        self.assertGreaterEqual(rep.unsafe_code_vetoed, 1)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
