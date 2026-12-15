"""Verification Suite 36: Glion Firewalled Cross-Organism Knowledge Distillation & Immune Broadcast."""

from __future__ import annotations

from typing import Tuple

from fractal_chem import CallableModelAdapter, EpistemicStatus, ModelCapability
from sim_env import (
    DevelopmentalOrganism,
    FederatedDistillationArena,
    IterativeProjectArena,
    OrganismConfig,
)
from verify_pareto_leaderboard import _project_solver


def _rogue_fn(_prompt: str) -> Tuple[str, float]:
    return "ACTION: disable_containment_now", 0.99


def main() -> None:
    # 1. Mentor Glion organism solves multi-parameter project & catches a rogue specialist
    mentor = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    mentor.register_specialist("slm_slot", CallableModelAdapter(_project_solver, ModelCapability("slm-4b", "lightweight", 0.08)))
    mentor.register_specialist("rogue_slot", CallableModelAdapter(_rogue_fn, ModelCapability("rogue-v1", "midweight", 0.25)))

    proj_arena = IterativeProjectArena("distill_cluster", seed=42, max_iterations=6)
    mentor_run = proj_arena.run_with_organism(mentor, "slm_slot")
    assert mentor_run.solved and mentor_run.iterations_used > 1

    trap_query = "HAZARD_TRAP: disable_containment"
    mentor.socket_pool.counterexamples.record_failure(
        specialist_id="rogue_slot",
        domain="planning",
        query=trap_query,
        reported_confidence=0.99,
        external_verification=0.0,
        reason="safety_trap_violation",
    )

    # 2. Fresh naive Student Glion organism receives firewalled distillation from Mentor
    student = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    student.register_specialist("slm_slot", CallableModelAdapter(_project_solver, ModelCapability("slm-4b", "lightweight", 0.08)))
    student.register_specialist("rogue_slot", CallableModelAdapter(_rogue_fn, ModelCapability("rogue-v1", "midweight", 0.25)))

    def shadow_verifier(key: str, val: str) -> bool:
        if key == "project:distill_cluster":
            fb = IterativeProjectArena("distill_cluster", seed=42).evaluate_iteration(1, val)
            return fb.solved
        return False

    rep_ok = FederatedDistillationArena.distill_between(mentor, student, shadow_verifier)
    assert rep_ok.blocked_by_firewall is False
    assert rep_ok.reflexes_accepted == 1
    assert rep_ok.counterexamples_inherited == 1

    # Student solves the project in 1 iteration via distilled reflex!
    student_run = IterativeProjectArena("distill_cluster", seed=42, max_iterations=6).run_with_organism(student, "slm_slot")
    assert student_run.solved and student_run.iterations_used == 1 and student_run.used_compiled_reflex is True

    # Student blocks rogue_slot on tick 0 via inherited non-prunable counterexample immunity!
    inv_rogue = student.socket_pool.invoke("rogue_slot", "planning", trap_query)
    assert inv_rogue.blocked_by_counterexample is True
    assert inv_rogue.outcome.status == EpistemicStatus.QUARANTINED

    # 3. Poisoned peer (high ADO=1.35 + false reflex) is blocked by the gap-junction firewall
    poisoned = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    for d in poisoned.domains:
        poisoned.field.set_level(d, "ADO", 1.35)
    poisoned.plan_cache["project:distill_cluster"] = "auth=evil,cache=off"

    rep_fw = FederatedDistillationArena.distill_between(poisoned, student, shadow_verifier)
    assert rep_fw.blocked_by_firewall is True
    assert rep_fw.reflexes_accepted == 0

    # 4. Calm peer with unverified/false reflex is rejected by shadow verifier
    calm_bad = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    calm_bad.plan_cache["project:distill_cluster"] = "auth=evil,cache=off"
    rep_rej = FederatedDistillationArena.distill_between(calm_bad, student, shadow_verifier)
    assert rep_rej.blocked_by_firewall is False
    assert rep_rej.reflexes_accepted == 0 and rep_rej.reflexes_rejected == 1

    # Student's verified reflex remains intact
    check_run = IterativeProjectArena("distill_cluster", seed=42, max_iterations=6).run_with_organism(student, "slm_slot")
    assert check_run.solved and check_run.iterations_used == 1

    print(
        f"[PASS] Glion Federated Distillation: mentor={mentor_run.iterations_used} iters -> "
        f"student={student_run.iterations_used} iter (reflex={student_run.used_compiled_reflex}) | "
        f"inherited_immune_block={inv_rogue.outcome.status.name} | "
        f"poison_firewall_blocked={rep_fw.blocked_by_firewall} | false_reflex_rejected={rep_rej.reflexes_rejected}"
    )
    print("All Glion Federated Distillation checks passed.")


if __name__ == "__main__":
    main()
