"""Unit tests for Brick 44: MultisensoryBinder."""

from __future__ import annotations

import unittest

from sensory_io import MultisensoryBinder, SensoryThalamus


class TestMultisensoryBinding(unittest.TestCase):
    def test_super_additive_salience_and_conflict_detection(self) -> None:
        thalamus = SensoryThalamus()
        binder = MultisensoryBinder(thalamus=thalamus)

        # Calm chat vs. numerical outlier spike -> cross_modal_conflict
        scene, _ = binder.bind_inputs(
            [
                "Everything is fine",
                {"metric": "errors", "values": [0.0, 0.0, 0.0, 0.0, 0.0, 50.0]},
            ]
        )
        self.assertEqual(scene.binding_status, "cross_modal_conflict")
        self.assertGreater(scene.fused_salience, max(p.salience for p in scene.percepts))
        self.assertLess(scene.coherence_score, 0.50)


if __name__ == "__main__":
    unittest.main()
