"""Unit tests for OpenEndedChallengeWorld (Brick 25)."""

from __future__ import annotations

import unittest

from sim_env import OpenEndedChallengeWorld


class TestOpenEndedChallengeWorld(unittest.TestCase):
    """Tests unbounded self-designed challenge escalation, resumability, and failure handling."""

    def test_unbounded_resumable_monotonic_escalation(self) -> None:
        world = OpenEndedChallengeWorld(seed=7)
        r1 = world.run_cycles(5)
        r2 = world.run_cycles(5)
        self.assertEqual(r1.total_solved, 5)
        self.assertEqual(r2.start_level, 6)
        self.assertEqual(r2.end_level, 10)
        self.assertTrue(r1.all_monotonically_harder)
        self.assertTrue(r2.all_monotonically_harder)
        self.assertGreater(r2.max_complexity, r1.max_complexity)
        self.assertEqual(world.current_level, 11)

    def test_unsolved_challenge_does_not_advance_level(self) -> None:
        weak_world = OpenEndedChallengeWorld(
            solver_fn=lambda _ch: {"solution_valid": False, "steps": [], "edge_cases": 0, "cost": 0.99}
        )
        out = weak_world.step()
        self.assertFalse(out.solved)
        self.assertEqual(out.level, 1)
        self.assertEqual(out.next_level_designed, 1)
        self.assertEqual(weak_world.current_level, 1)


if __name__ == "__main__":
    unittest.main()
