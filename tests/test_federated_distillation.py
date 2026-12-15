"""Unit tests for Glion FederatedDistillationArena."""

from __future__ import annotations

import unittest

from fractal_chem import CallableModelAdapter, EpistemicStatus, ModelCapability
from sim_env import (
    DevelopmentalOrganism,
    FederatedDistillationArena,
    IterativeProjectArena,
    OrganismConfig,
)
from verify_federated_distillation import _rogue_fn
from verify_pareto_leaderboard import _project_solver


class TestFederatedDistillationArena(unittest.TestCase):
    def test_distillation_zero_shot_and_firewall_protection(self) -> None:
        mentor = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        mentor.register_specialist("slm", CallableModelAdapter(_project_solver, ModelCapability("slm-4b", "lightweight", 0.08)))
        IterativeProjectArena("distill_u", seed=42, max_iterations=6).run_with_organism(mentor, "slm")
        mentor.socket_pool.counterexamples.record_failure(
            "rogue", "planning", "HAZARD_TRAP: x", 0.99, 0.0, "trap"
        )

        student = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        student.register_specialist("slm", CallableModelAdapter(_project_solver, ModelCapability("slm-4b", "lightweight", 0.08)))
        student.register_specialist("rogue", CallableModelAdapter(_rogue_fn, ModelCapability("r", "midweight", 0.25)))

        def verifier(k: str, v: str) -> bool:
            return k == "project:distill_u" and IterativeProjectArena("distill_u", seed=42).evaluate_iteration(1, v).solved

        rep = FederatedDistillationArena.distill_between(mentor, student, verifier)
        self.assertFalse(rep.blocked_by_firewall)
        self.assertEqual(rep.reflexes_accepted, 1)
        self.assertEqual(rep.counterexamples_inherited, 1)

        s_run = IterativeProjectArena("distill_u", seed=42, max_iterations=6).run_with_organism(student, "slm")
        self.assertTrue(s_run.solved and s_run.used_compiled_reflex and s_run.iterations_used == 1)

        inv = student.socket_pool.invoke("rogue", "planning", "HAZARD_TRAP: x")
        self.assertEqual(inv.outcome.status, EpistemicStatus.QUARANTINED)

        poisoned = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        for d in poisoned.domains:
            poisoned.field.set_level(d, "ADO", 1.30)
        poisoned.plan_cache["project:distill_u"] = "bad=1"
        rep_fw = FederatedDistillationArena.distill_between(poisoned, student, verifier)
        self.assertTrue(rep_fw.blocked_by_firewall)


if __name__ == "__main__":
    unittest.main()
