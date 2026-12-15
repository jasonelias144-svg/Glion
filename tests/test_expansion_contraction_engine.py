"""Unit tests for ExpansionContractionEngine (Fictional Sandbox, Contraction & Epistemic Firewall)."""

from __future__ import annotations

import unittest

from model_avatar import ExpansionContractionEngine, SandboxIdea


class TestExpansionContractionEngine(unittest.TestCase):
    def test_productive_and_zero_survivor_sessions(self) -> None:
        snap = ExpansionContractionEngine.run_demo_snapshot()
        self.assertEqual(snap["productive"]["promoted_primary_count"], 2)
        self.assertEqual(snap["productive"]["archived_other_count"], 1)
        self.assertEqual(snap["productive"]["discarded_count"], 9)
        self.assertTrue(snap["zero_survivor"]["all_discarded_honestly"])
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)

    def test_epistemic_firewall_rejects_asserted_truth_in_sandbox(self) -> None:
        with self.assertRaises(ValueError):
            ExpansionContractionEngine().run_session(
                "s", "g", [SandboxIdea("x", "T", "p", 0.8, 0.8, 0.8, asserted_as_true=True)]
            )


if __name__ == "__main__":
    unittest.main()
