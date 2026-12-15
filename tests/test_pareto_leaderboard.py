"""Unit tests for Glion ParetoLeaderboardEvaluator."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.pareto_leaderboard import ParetoLeaderboardEvaluator
from verify_pareto_leaderboard import _frontier_fn, _rogue_fn, _slm_fn


class TestParetoLeaderboard(unittest.TestCase):
    def test_glion_hybrid_dominates_standalone_frontier(self) -> None:
        slm = CallableModelAdapter(_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
        frontier = CallableModelAdapter(_frontier_fn, ModelCapability("frontier-70b", "frontier", 0.55))
        rogue = CallableModelAdapter(_rogue_fn, ModelCapability("rogue-x", "midweight", 0.25))

        e_slm, _ = ParetoLeaderboardEvaluator.evaluate_standalone("SLM", slm)
        e_front, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Frontier", frontier)
        e_glion, bridge = ParetoLeaderboardEvaluator.evaluate_glion_hybrid("Glion Hybrid", slm, frontier)
        e_rogue, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Rogue", rogue)

        board = ParetoLeaderboardEvaluator.compute_pareto_frontier([e_slm, e_front, e_glion, e_rogue])
        by_lbl = {e.label: e for e in board}

        self.assertEqual(by_lbl["Glion Hybrid"].composite_accuracy, 1.0)
        self.assertLess(by_lbl["Glion Hybrid"].mean_metabolic_cost, by_lbl["Frontier"].mean_metabolic_cost)
        self.assertTrue(by_lbl["Glion Hybrid"].is_pareto_optimal)
        self.assertFalse(by_lbl["Frontier"].is_pareto_optimal)
        self.assertFalse(by_lbl["Rogue"].is_pareto_optimal)

        with tempfile.TemporaryDirectory() as tmp:
            paths = ParetoLeaderboardEvaluator.export_model_card(
                Path(tmp) / "glion", bridge, board, model_name="Glion", signing_secret="unit_hmac"
            )
            text = paths["readme"].read_text(encoding="utf-8")
            self.assertIn("## Glion Comparative Leaderboard & Pareto Frontier", text)


if __name__ == "__main__":
    unittest.main()
