"""Verification Suite 35: Glion Live Neurogenesis, Mutant Apoptosis & Unseen-Domain Graduation."""

from __future__ import annotations

from typing import Callable, Tuple

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, NeurogenicSpecializationArena, OrganismConfig


def _naive_generalist(prompt: str) -> Tuple[str, float]:
    return "ACTION: unknown_domain", 0.85


def _mutant_factory(cid: str) -> Callable[[str], Tuple[str, float]]:
    if cid.endswith("_1"):
        # Mutant 1: hallucinating bad mutant -> must be reaped via APOPTOSIS
        return lambda _p: ("ACTION: wrong_guess", 0.92)

    # Mutant 2: competent sql_graph specialist -> must graduate into live Order1SocketPool
    def _sql_graph_specialist(prompt: str) -> Tuple[str, float]:
        if "SUM(amt)" in prompt:
            return "ACTION: 250", 0.94
        if "A->B, B->C, C->A" in prompt:
            return "ACTION: CYCLE", 0.95
        if "1-2-3-4-1" in prompt:
            return "ACTION: BIPARTITE", 0.93
        if "Second-highest distinct" in prompt:
            return "ACTION: 91", 0.94
        return "ACTION: unknown", 0.20

    return _sql_graph_specialist


def main() -> None:
    org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    org.register_specialist(
        "generalist_slm",
        CallableModelAdapter(_naive_generalist, ModelCapability("slm-gen-4b", "lightweight", 0.08)),
    )

    arena = NeurogenicSpecializationArena()
    report = arena.run_evolution(org, "generalist_slm", _mutant_factory)

    assert report.baseline_passed == 0
    assert len(report.spawned_candidates) == 2
    assert report.reaped_mutants == ["sql_graph_spec_1"]
    assert report.graduated_specialists == ["sql_graph_spec_2"]
    assert org.socket_pool.has_socket("sql_graph_spec_2") is True
    assert org.socket_pool.has_socket("sql_graph_spec_1") is False
    assert report.routed_specialist_id == "sql_graph_spec_2"
    assert report.post_graduation_passed == 4

    print(
        f"[PASS] Glion Neurogenesis Evolution ({report.domain}): "
        f"baseline={report.baseline_passed}/{report.total_tasks} -> "
        f"post_graduation={report.post_graduation_passed}/{report.total_tasks} | "
        f"reaped={report.reaped_mutants} | graduated={report.graduated_specialists} | "
        f"routed={report.routed_specialist_id}"
    )
    print("All Glion Neurogenic Specialization checks passed.")


if __name__ == "__main__":
    main()
