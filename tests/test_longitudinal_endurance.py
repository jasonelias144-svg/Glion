"""Unit tests for Glion LongitudinalEnduranceArena."""

from __future__ import annotations

import unittest

from sim_env import LongitudinalEnduranceArena
from verify_federated_distillation import _rogue_fn
from verify_neurogenic_specialization import _mutant_factory
from verify_pareto_leaderboard import _slm_fn


class TestLongitudinalEnduranceArena(unittest.TestCase):
    def test_120_tick_lifecycle_zero_catastrophic_forgetting(self) -> None:
        rep = LongitudinalEnduranceArena.run_120_tick_lifecycle(_slm_fn, _rogue_fn, _mutant_factory)
        self.assertEqual(rep.total_ticks, 120)
        self.assertGreaterEqual(rep.total_sleep_cycles, 1)
        self.assertTrue(rep.epoch1_immune_retained)
        self.assertTrue(rep.epoch2_concept_shift_retained)
        self.assertTrue(rep.epoch3_neurogenic_retained)
        self.assertLess(rep.end_mean_ado, 0.65)
        self.assertTrue(rep.all_invariants_held)


if __name__ == "__main__":
    unittest.main()
