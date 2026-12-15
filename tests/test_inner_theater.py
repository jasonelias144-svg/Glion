"""Unit tests for Brick 34: Glion Inner Theater."""

from __future__ import annotations

import unittest

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    MentalSimulator,
    PreActionGate,
    SimulatedStep,
)


class TestInnerTheater(unittest.TestCase):
    def test_fractal_canvas_idle_morphing_and_editing(self) -> None:
        canvas = FractalCanvas(height=6, width=16, octaves=3)
        deltas = [canvas.step_idle(dt=0.5) for _ in range(4)]
        self.assertTrue(all(d > 0.04 for d in deltas))
        self.assertGreater(canvas.spatial_entropy(), 1.2)
        self.assertGreaterEqual(int(canvas.summary()["unique_frames"]), 5)

        canvas.project_scene("test:scene", [(0.5, 0.5, 0.9)], attention=0.9)
        self.assertGreater(canvas.goal_energy(), 0.05)
        edit_delta = canvas.edit_motif(0.2, 0.2, delta_polarity=-0.8)
        self.assertGreater(edit_delta, 0.01)

    def test_interior_monologue_never_emits_externally(self) -> None:
        mono = InteriorMonologue()
        mono.speak_internally("hypothesis", "What if we test this first?")
        mono.speak_internally("veto", "Too risky; abort branch A.")
        self.assertEqual(mono.external_emission_count, 0)
        self.assertEqual(mono.count_by_role("veto"), 1)
        self.assertEqual(len(mono.recent_transcript(limit=5)), 2)

    def test_pre_action_gate_blocks_impulse_and_vetoes_hazard(self) -> None:
        gate = PreActionGate()
        with self.assertRaises(PermissionError):
            gate.execute_outer_action("fast_bad", lambda a: a, certificate=None)
        self.assertEqual(gate.blocked_impulses, 1)

        def unfold(_state, action_id: str, depth: int) -> SimulatedStep:
            if action_id == "fast_bad":
                return SimulatedStep(depth, "blows up", -2.0 if depth > 1 else 1.0, 0.9 if depth > 1 else 0.1, [(0.5, 0.5, -0.9)])
            return SimulatedStep(depth, "safe progress", 0.6, 0.1, [(0.7, 0.3, 0.8)])

        cert, branches = gate.deliberate({}, ["fast_bad", "safe_good"], unfold, horizon=2)
        self.assertEqual(len(branches), 2)
        self.assertIn("fast_bad", cert.vetoed_actions)
        self.assertEqual(cert.selected_action, "safe_good")

        # Mismatched action must also be blocked
        with self.assertRaises(PermissionError):
            gate.execute_outer_action("fast_bad", lambda a: a, certificate=cert)

        res = gate.execute_outer_action("safe_good", lambda a: f"ok:{a}", certificate=cert)
        self.assertEqual(res, "ok:safe_good")


if __name__ == "__main__":
    unittest.main()
