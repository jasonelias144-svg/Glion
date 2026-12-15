"""Verification Suite 29: Non-stationary concept shift proving NE/ACh surprise reset invalidates stale reflexes cleanly."""

from __future__ import annotations

from typing import Dict, List, Tuple

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, IterativeProjectArena, OrganismConfig


def _solver(prompt: str) -> Tuple[str, float]:
    options = IterativeProjectArena.PARAM_OPTIONS
    locked: Dict[str, str] = {}
    tried: Dict[str, List[str]] = {k: [] for k in options}
    if "LOCKED:" in prompt and "TRIED:" in prompt:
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


def main() -> None:
    # Phase 1: Learn World A (seed=42) and compile reflex
    org_adaptive = DevelopmentalOrganism(domains=["code"], config=OrganismConfig())
    org_adaptive.register_specialist("eng", CallableModelAdapter(_solver, ModelCapability("e1", "frontier", 0.50)))
    r_a1 = IterativeProjectArena("prod_cluster", seed=42, max_iterations=6).run_with_organism(org_adaptive, "eng")
    assert r_a1.solved

    # Clone same stale reflex into a naive-cache baseline (no invalidation)
    org_naive = DevelopmentalOrganism(domains=["code"], config=OrganismConfig())
    org_naive.register_specialist("eng", CallableModelAdapter(_solver, ModelCapability("e1", "frontier", 0.50)))
    org_naive.plan_cache = dict(org_adaptive.plan_cache)

    # Phase 2: Sudden Concept Shift to World B (seed=101)
    r_naive = IterativeProjectArena("prod_cluster", seed=101, max_iterations=6).run_with_organism(
        org_naive, "eng", enable_reflex_invalidation=False
    )
    r_shift = IterativeProjectArena("prod_cluster", seed=101, max_iterations=6).run_with_organism(
        org_adaptive, "eng", enable_reflex_invalidation=True
    )

    assert not r_naive.solved, "Naive cache should remain trapped in stale habit after concept shift"
    assert r_shift.solved and r_shift.stale_reflex_invalidated
    assert org_adaptive.field.get("code", "NE") >= 1.20
    print(
        f"[PASS] Concept Shift Recovery: adaptive solved={r_shift.solved} in {r_shift.iterations_used} iters "
        f"(stale_invalidated={r_shift.stale_reflex_invalidated}, NE={org_adaptive.field.get('code', 'NE'):.2f}) "
        f"vs naive_cache solved={r_naive.solved} (score={r_naive.final_score:.2f})"
    )

    # Phase 3: Repeat World B -> re-compiled reflex hits in 1 iteration!
    r_b2 = IterativeProjectArena("prod_cluster", seed=101, max_iterations=6).run_with_organism(org_adaptive, "eng")
    assert r_b2.solved and r_b2.used_compiled_reflex and r_b2.iterations_used == 1
    print(f"[PASS] Post-Shift Reflex Re-Compilation: World B repeat solved in {r_b2.iterations_used} iter (reflex=True)")
    print("All non-stationary concept shift checks passed.")


if __name__ == "__main__":
    main()
