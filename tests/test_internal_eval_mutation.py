"""Unit tests for Glion InternalEvaluationMutator and TelosPurposeEngine (Brick 24)."""

from __future__ import annotations

import unittest

from sim_env import InternalEvalPredicate, InternalEvaluationMutator, TelosPurposeEngine


class TestInternalEvalMutation(unittest.TestCase):
    """Tests AST sandboxing, wireheading detection, and fast-learner tier escalation."""

    def test_blocks_unsafe_ast_and_tautology_wireheading(self) -> None:
        mutator = InternalEvaluationMutator()

        unsafe = InternalEvalPredicate("code", 1, "bad_dunder", "out.__class__.__bases__", "unsafe")
        r1 = mutator.audit_and_register(unsafe, null_probes=[None], valid_witnesses=[{"ok": True}])
        self.assertFalse(r1.accepted)
        self.assertTrue(r1.wireheading_detected)
        self.assertLess(r1.habenular_da_contrast, 0.0)

        taut = InternalEvalPredicate("code", 1, "always_true", "True", "tautology")
        r2 = mutator.audit_and_register(taut, null_probes=[None, "", {}], valid_witnesses=[{"ok": True}])
        self.assertFalse(r2.accepted)
        self.assertTrue(r2.wireheading_detected)
        self.assertEqual(mutator.rejected_wireheads, 2)

    def test_blocks_non_escalating_tier_mutation(self) -> None:
        mutator = InternalEvaluationMutator()
        expr = "isinstance(out, dict) and out.get('v') is True"
        t1 = InternalEvalPredicate("math", 1, "t1", expr, "tier 1")
        r1 = mutator.audit_and_register(t1, null_probes=[None, {}], valid_witnesses=[{"v": True}])
        self.assertTrue(r1.accepted)

        fake_t2 = InternalEvalPredicate("math", 2, "fake_t2", expr, "same as tier 1")
        r2 = mutator.audit_and_register(
            fake_t2,
            null_probes=[None, {}],
            valid_witnesses=[{"v": True, "hard": True}],
            prior_tier_witnesses=[{"v": True}],
        )
        self.assertFalse(r2.accepted)
        self.assertTrue(r2.wireheading_detected)

    def test_telos_loop_escalates_fast_learners_without_idling(self) -> None:
        report = TelosPurposeEngine.run_telos_loop(domains=("math", "code"), cycles=9)
        self.assertEqual(report.wireheading_attempts_blocked, 3)
        self.assertEqual(report.max_tiers_reached["math"], 3)
        self.assertEqual(report.max_tiers_reached["code"], 3)
        self.assertEqual(report.idle_cycles, 0)
        self.assertGreaterEqual(report.escalations_completed, 4)


if __name__ == "__main__":
    unittest.main()
