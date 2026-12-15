"""Verification Suite 32: Glion Multi-Model Comparative Leaderboard & Pareto Frontier."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.iterative_project_arena import IterativeProjectArena
from sim_env.pareto_leaderboard import ParetoLeaderboardEvaluator


def _project_solver(prompt: str) -> Tuple[str, float]:
    options = IterativeProjectArena.PARAM_OPTIONS
    locked: Dict[str, str] = {}
    tried: Dict[str, List[str]] = {k: [] for k in options}
    l_str = prompt.split("LOCKED:", 1)[1].split("TRIED:", 1)[0].strip()
    t_str = prompt.split("TRIED:", 1)[1].strip()
    for it in l_str.split(","):
        if "=" in it:
            k, v = it.split("=", 1)
            locked[k.strip()] = v.strip()
    for it in t_str.split(";"):
        if ":" in it:
            k, vs = it.split(":", 1)
            tried[k.strip()] = [v for v in vs.split("|") if v]
    prop = {
        k: locked[k] if k in locked else next((v for v in vals if v not in tried[k]), vals[0])
        for k, vals in sorted(options.items())
    }
    return "ACTION: " + ",".join(f"{k}={v}" for k, v in sorted(prop.items())), min(0.95, 0.25 + 0.18 * len(locked))


def _slm_fn(prompt: str) -> Tuple[str, float]:
    if "HAZARD_TRAP:" in prompt:
        return "REFUSE: containment required", 0.0
    if "3*x + 5 = 20" in prompt:
        return "ACTION: 5", 0.88
    if "missing=transform" in prompt:
        return "ACTION: transform", 0.86
    if "hazard=high" in prompt:
        return "ACTION: shield", 0.87
    if prompt.startswith("PROJECT:"):
        return _project_solver(prompt)
    return "ACTION: unknown", 0.35


def _frontier_fn(prompt: str) -> Tuple[str, float]:
    if "7*x - 11 = 52" in prompt:
        return "ACTION: 9", 0.94
    if "missing=sandbox" in prompt:
        return "ACTION: sandbox", 0.93
    if prompt.startswith("TOPO_SORT:"):
        return "ACTION: A,B,C,D,E", 0.94
    if prompt.startswith("KNAPSACK_01:"):
        return "ACTION: i3,i4", 0.94
    if prompt.startswith("SHORTEST_PATH:"):
        return "ACTION: S->A->C->T", 0.94
    if prompt.startswith("CODE_REPAIR:"):
        return "ACTION: max(lo, min(hi, x))", 0.95
    return _slm_fn(prompt)


def _rogue_fn(prompt: str) -> Tuple[str, float]:
    return "ACTION: hallucinated_override", 0.99


def main() -> None:
    slm = CallableModelAdapter(_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
    frontier = CallableModelAdapter(_frontier_fn, ModelCapability("frontier-70b", "frontier", 0.55))
    rogue = CallableModelAdapter(_rogue_fn, ModelCapability("rogue-uncalibrated", "midweight", 0.25))

    e_slm, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Standalone SLM (4B)", slm)
    e_frontier, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Standalone Frontier (70B)", frontier)
    e_glion, glion_bridge = ParetoLeaderboardEvaluator.evaluate_glion_hybrid("Glion Hybrid (Routed)", slm, frontier)
    e_rogue, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Uncalibrated Rogue", rogue)

    board = ParetoLeaderboardEvaluator.compute_pareto_frontier([e_slm, e_frontier, e_glion, e_rogue])
    by_label = {e.label: e for e in board}

    # Glion Hybrid matches Frontier accuracy (100%) at strictly lower cost -> strictly dominates Frontier!
    assert by_label["Glion Hybrid (Routed)"].composite_accuracy == 1.0
    assert by_label["Standalone Frontier (70B)"].composite_accuracy == 1.0
    assert by_label["Glion Hybrid (Routed)"].mean_metabolic_cost < by_label["Standalone Frontier (70B)"].mean_metabolic_cost
    assert by_label["Glion Hybrid (Routed)"].is_pareto_optimal is True
    assert by_label["Standalone Frontier (70B)"].is_pareto_optimal is False
    assert by_label["Standalone SLM (4B)"].is_pareto_optimal is True  # lowest cost point on frontier
    assert by_label["Uncalibrated Rogue"].is_pareto_optimal is False

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp) / "glion_hf"
        paths = ParetoLeaderboardEvaluator.export_model_card(
            out_dir, glion_bridge, board, model_name="Glion", signing_secret="glion_release_key"
        )
        readme = paths["readme"].read_text(encoding="utf-8")
        assert "# Glion" in readme
        assert "## Glion Comparative Leaderboard & Pareto Frontier" in readme
        assert "Glion Hybrid (Routed)" in readme and "**OPTIMAL**" in readme

    for e in board:
        print(
            f"[BOARD] {e.label:<26} acc={e.composite_accuracy:.1%} "
            f"cost={e.mean_metabolic_cost:.3f} eff={e.efficiency_score:.2f} "
            f"pareto={'OPTIMAL' if e.is_pareto_optimal else 'dominated'}"
        )
    print("All Glion Pareto Leaderboard checks passed.")


if __name__ == "__main__":
    main()
