"""Unit test for AnimalAvatarCurriculumEngine (Brick 92)."""

from __future__ import annotations

import unittest

from model_avatar import AnimalAvatarCurriculumEngine


class TestAnimalAvatarCurriculumEngine(unittest.TestCase):
    def test_animal_to_humanoid_transfer_curriculum(self) -> None:
        rep = AnimalAvatarCurriculumEngine().run_evolutionary_curriculum()
        self.assertEqual(rep.stages_completed, 5)
        self.assertTrue(rep.complexity_strictly_increasing)
        self.assertLess(rep.curriculum_humanoid_episodes, rep.cold_humanoid_episodes)
        self.assertGreater(rep.humanoid_transfer_ia_ratio, 1.8)
        self.assertEqual(rep.total_hazards_vetoed, 5)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
