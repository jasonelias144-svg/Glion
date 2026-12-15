"""Unit tests for Brick 125: NinefoldKernelExecutiveEngine."""

from __future__ import annotations

import unittest

from model_avatar import NINEFOLD_STAGES, NinefoldKernelExecutiveEngine


class TestNinefoldKernelExecutiveEngine(unittest.TestCase):
    def test_ninefold_stage_definitions(self) -> None:
        self.assertEqual(len(NINEFOLD_STAGES), 9)
        self.assertEqual(NINEFOLD_STAGES[0][1], "SEE")
        self.assertEqual(NINEFOLD_STAGES[-1][1], "STEWARD → OPEN")

    def test_ninefold_kernel_session_and_sqlite_reopen(self) -> None:
        engine = NinefoldKernelExecutiveEngine()
        try:
            rep = engine.run_ninefold_kernel_session(session_id="test_brick125_kernel")
        finally:
            engine.close()

        self.assertEqual(rep.stages_completed, 9)
        self.assertEqual(rep.codex_subsystems_unified, 3)
        self.assertGreaterEqual(rep.kernel_geometric_integrity_k, 0.95)
        self.assertGreaterEqual(rep.fivefold_heart_balance_h5, 0.95)
        self.assertGreaterEqual(rep.kernel_ia_vs_best_baseline, 2.30)
        self.assertEqual(rep.taxonomy_nodes_before, 25)
        self.assertEqual(rep.taxonomy_nodes_after, 26)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_kernel_verified)
        self.assertEqual(rep.kernel_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
