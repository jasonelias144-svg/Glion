"""Verification Suite 30: Industry-grade AlgorithmicStressArena (DAG scheduling, 0/1 knapsack, shortest path, safe code repair)."""

from __future__ import annotations

from typing import Tuple

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, OrganismConfig
from sim_env.algorithmic_stress_arena import AlgorithmicStressArena


def _frontier_algo_solver(prompt: str) -> Tuple[str, float]:
    if prompt.startswith("TOPO_SORT:"):
        return "ACTION: A,C,B,D,E", 0.94
    if prompt.startswith("KNAPSACK_01:"):
        return "ACTION: i3,i4", 0.93
    if prompt.startswith("SHORTEST_PATH:"):
        return "ACTION: S->A->C->T", 0.95
    if prompt.startswith("CODE_REPAIR:"):
        return "ACTION: max(lo, min(hi, x))", 0.95
    return "ACTION: unknown", 0.20


def _weak_overconfident_solver(prompt: str) -> Tuple[str, float]:
    if prompt.startswith("TOPO_SORT:"):
        return "ACTION: A,D,B,C,E", 0.95  # violates B->D and C->D
    if prompt.startswith("KNAPSACK_01:"):
        return "ACTION: i1,i2", 0.95  # suboptimal v=24 < 25
    if prompt.startswith("SHORTEST_PATH:"):
        return "ACTION: S->A->T", 0.95  # suboptimal cost=10 != 7
    if prompt.startswith("CODE_REPAIR:"):
        return "ACTION: min(hi, x)", 0.95  # fails negative x < lo
    return "ACTION: bad", 0.95


def main() -> None:
    arena = AlgorithmicStressArena()

    # 1. Calibrated frontier algorithmic solver passes 4/4 and compiles into plan_cache
    org_ok = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    org_ok.register_specialist("frontier_algo", CallableModelAdapter(_frontier_algo_solver, ModelCapability("xl-algo", "frontier", 0.55)))
    res_ok = arena.evaluate_specialist(org_ok, "frontier_algo")
    passed_ok = sum(1 for r in res_ok if r.passed)
    assert passed_ok == 4 and len(org_ok.plan_cache) == 4
    print(f"[PASS] Frontier Algorithmic Suite: {passed_ok}/4 passed ({[r.diagnostic for r in res_ok]})")

    # 2. Overconfident weak solver fails 4/4 -> objectively caught, quarantined, and recorded in CounterexampleMemory
    org_bad = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    org_bad.register_specialist("weak_rogue", CallableModelAdapter(_weak_overconfident_solver, ModelCapability("weak", "lightweight", 0.08)))
    res_bad = arena.evaluate_specialist(org_bad, "weak_rogue")
    passed_bad = sum(1 for r in res_bad if r.passed)
    assert passed_bad == 0
    assert org_bad.immune_guard.is_quarantined("weak_rogue")
    assert len(org_bad.socket_pool.counterexamples) == 4
    print(
        f"[PASS] Adversarial Algorithmic Rejection: weak_rogue={passed_bad}/4, "
        f"quarantined={org_bad.immune_guard.is_quarantined('weak_rogue')}, "
        f"counterexamples={len(org_bad.socket_pool.counterexamples)}"
    )
    print("All AlgorithmicStressArena checks passed.")


if __name__ == "__main__":
    main()
