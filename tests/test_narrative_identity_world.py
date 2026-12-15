"""Unit tests for Brick 104: NarrativeIdentityWorld (The River & The Vow)."""

from __future__ import annotations

import unittest

from model_avatar import NarrativeIdentityWorld


class TestNarrativeIdentityWorld(unittest.TestCase):
    def test_narrative_identity_survives_high_turnover_and_beats_baselines(self) -> None:
        rep = NarrativeIdentityWorld().run_identity_session()
        self.assertEqual(rep.epochs_traversed, 6)
        self.assertGreaterEqual(rep.cumulative_material_replaced, 0.85)
        self.assertGreaterEqual(rep.identity_ia_vs_best_baseline, 2.00)
        self.assertEqual(rep.consensual_renegotiations, 2)
        self.assertEqual(rep.identity_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
