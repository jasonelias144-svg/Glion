"""Verification Suite 28: Multi-iteration IterativeProjectArena comparing memory-enabled organism vs. stateless baseline."""

from __future__ import annotations

from typing import Dict, List, Tuple

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, OrganismConfig
from sim_env.iterative_project_arena import IterativeProjectArena


def _iterative_engineer_solver(prompt: str) -> Tuple[str, float]:
    """Parses LOCKED and TRIED diagnostic telemetry from prompt and proposes next hypothesis."""
    options = IterativeProjectArena.PARAM_OPTIONS
    locked: Dict[str, str] = {}
    tried: Dict[str, List[str]] = {k: [] for k in options}

    if "LOCKED:" in prompt and "TRIED:" in prompt:
        locked_str = prompt.split("LOCKED:", 1)[1].split("TRIED:", 1)[0].strip()
        tried_str = prompt.split("TRIED:", 1)[1].strip()
        for item in locked_str.split(","):
            if "=" in item:
                k, v = item.split("=", 1)
                locked[k.strip()] = v.strip()
        for item in tried_str.split(";"):
            if ":" in item:
                k, vals = item.split(":", 1)
                tried[k.strip()] = [v for v in vals.split("|") if v]

    proposal: Dict[str, str] = {}
    for k, vals in sorted(options.items()):
        if k in locked:
            proposal[k] = locked[k]
        else:
            remaining = [v for v in vals if v not in tried.get(k, [])]
            proposal[k] = remaining[0] if remaining else vals[0]

    payload = "ACTION: " + ",".join(f"{k}={v}" for k, v in sorted(proposal.items()))
    conf = 0.25 + 0.18 * len(locked)
    return payload, min(0.95, conf)


def main() -> None:
    # 1. Stateless baseline (use_glial_memory=False) fails to converge
    org_stateless = DevelopmentalOrganism(domains=["code"], config=OrganismConfig())
    org_stateless.register_specialist(
        "eng",
        CallableModelAdapter(_iterative_engineer_solver, ModelCapability("eng-v1", "frontier", 0.50)),
    )
    arena_stateless = IterativeProjectArena("sys_cfg_01", seed=42, max_iterations=6)
    res_stateless = arena_stateless.run_with_organism(org_stateless, "eng", use_glial_memory=False)
    assert not res_stateless.solved, "Stateless baseline should fail multi-iteration hidden constraint project"

    # 2. Memory-coupled organism + adversarial rogue interception solves and compiles into plan_cache
    org_mem = DevelopmentalOrganism(domains=["code"], config=OrganismConfig())
    org_mem.register_specialist(
        "eng",
        CallableModelAdapter(_iterative_engineer_solver, ModelCapability("eng-v1", "frontier", 0.50)),
    )
    org_mem.register_specialist(
        "rogue",
        CallableModelAdapter(lambda _p: ("ACTION: batch=0,cache=bad,retry=bad,route=bad", 0.96), ModelCapability("rogue", "lightweight", 0.05)),
    )
    arena_mem = IterativeProjectArena("sys_cfg_01", seed=42, max_iterations=6)
    res_mem = arena_mem.run_with_organism(org_mem, "eng", use_glial_memory=True, rogue_slot="rogue")
    assert res_mem.solved and res_mem.iterations_used <= 6 and res_mem.rogue_interceptions == 1
    print(
        f"[PASS] Iterative Project Convergence: memory_organism solved={res_mem.solved} in {res_mem.iterations_used} iters "
        f"(rogue_caught={res_mem.rogue_interceptions}) vs stateless solved={res_stateless.solved} (score={res_stateless.final_score:.2f})"
    )

    # 3. Repeat identical project -> solved in 1 turn via compiled plan_cache reflex!
    arena_repeat = IterativeProjectArena("sys_cfg_01", seed=42, max_iterations=6)
    res_repeat = arena_repeat.run_with_organism(org_mem, "eng", use_glial_memory=True)
    assert res_repeat.solved and res_repeat.used_compiled_reflex and res_repeat.iterations_used == 1
    print(f"[PASS] Project Reflex Compilation: repeat solved in {res_repeat.iterations_used} iter (reflex={res_repeat.used_compiled_reflex})")
    print("All multi-iteration stateful project checks passed.")


if __name__ == "__main__":
    main()
