"""Unit tests for Brick 135: OpenWorldsFederationSubspaceEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    LATERAL_FEDERATION_BRIDGES,
    OpenWorldsFederationSubspaceEngine,
    ROOM_HEAD_FORMAT,
)


class TestOpenWorldsFederationSubspaceEngine(unittest.TestCase):
    def test_room_head_and_bridges_constants(self) -> None:
        self.assertEqual(ROOM_HEAD_FORMAT, "open-worlds/room-head/v1")
        self.assertEqual(len(LATERAL_FEDERATION_BRIDGES), 3)

    def test_portable_fallback_federation_subspace(self) -> None:
        engine = OpenWorldsFederationSubspaceEngine()
        try:
            rep = engine.run_federation_subspace_session(
                use_real_files_if_present=False,
                session_id="test_brick135_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_files)
        self.assertEqual(rep.stage_012_files_cataloged, 1)
        self.assertEqual(rep.drift_steps_evaluated, 6)
        self.assertLess(rep.max_invariant_subspace_error, 1e-8)
        self.assertEqual(rep.hebbian_exact_recalls, 4)
        self.assertEqual(rep.federation_transits_verified, 4)
        self.assertGreaterEqual(rep.utility_u_federation, 0.99)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_federation_verified)
        self.assertEqual(rep.federation_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
