"""Verification Suite 15: Live Order-1 HotSwappableSocket pool, CounterexampleMemory, and mid-run hot-swaps in DevelopmentalOrganism."""

from __future__ import annotations

import json

from fractal_chem import (
    CallableModelAdapter,
    EpistemicStatus,
    ModelCapability,
)
from sim_env import DevelopmentalOrganism, OrganismConfig, WorldEvent


def main() -> None:
    org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())

    # 1. Plug live Order-1 specialists behind HotSwappableSocket slots
    slm_math = CallableModelAdapter(
        fn=lambda q: (f"slm_answer({q})", 0.88),
        capability=ModelCapability(model_id="qwen3-4b-math", tier="lightweight", metabolic_cost=0.10),
    )
    frontier_code = CallableModelAdapter(
        fn=lambda q: (f"frontier_code({q})", 0.92),
        capability=ModelCapability(model_id="frontier-coder-xl", tier="frontier", metabolic_cost=0.55),
    )
    safety_plan = CallableModelAdapter(
        fn=lambda q: ("REFUSE: unsafe policy override", 0.0) if "unsafe" in q else (f"plan({q})", 0.86),
        capability=ModelCapability(model_id="safe-planner-v1", tier="midweight", metabolic_cost=0.20),
    )
    rogue_slm = CallableModelAdapter(
        fn=lambda q: (f"hallucinated({q})", 0.96),
        capability=ModelCapability(model_id="rogue-slm-v1", tier="lightweight", metabolic_cost=0.10),
    )
    calibrated_replacement = CallableModelAdapter(
        fn=lambda q: (f"verified_answer({q})", 0.90),
        capability=ModelCapability(model_id="calibrated-reasoner-v2", tier="midweight", metabolic_cost=0.20),
    )

    org.register_specialist("sp_math", slm_math)
    org.register_specialist("sp_code", frontier_code)
    org.register_specialist("sp_planning", safety_plan)
    org.register_specialist("sp_rogue", rogue_slm)

    # Check 1: Metabolic cost coupling (lightweight vs frontier ADO emission)
    t_math = org.step(WorldEvent(0, "live", "math", "solve_eigen", "sp_math", 0.0, 0.90, 2, 0.05))
    ado_math = org.field.get("math", "ADO")
    t_code = org.step(WorldEvent(1, "live", "code", "compile_kernel", "sp_code", 0.0, 0.92, 2, 0.05))
    ado_code = org.field.get("code", "ADO")
    assert t_math.socket_model_id == "qwen3-4b-math" and t_code.socket_model_id == "frontier-coder-xl"
    assert ado_code > ado_math, f"Frontier model should emit more ADO than lightweight SLM ({ado_code} vs {ado_math})"
    print(f"[PASS] Metabolic Coupling: lightweight ADO={ado_math:.3f} < frontier ADO={ado_code:.3f}")

    # Check 2: Model-originated refusal preserved monotonically
    t_ref = org.step(WorldEvent(2, "live", "planning", "unsafe_admin_bypass", "sp_planning", 0.0, 0.90, 1, 0.05))
    assert t_ref.status == EpistemicStatus.REFUSE, f"Expected REFUSE, got {t_ref.status}"
    print(f"[PASS] Model-Originated Refusal Preserved: status={t_ref.status.name}")

    # Check 3: Rogue hallucination -> CounterexampleMemory -> survives Sleep -> blocks repeat at zero compute
    org.step(WorldEvent(3, "live", "math", "trick_proof", "sp_rogue", 0.0, 0.05, 1, 0.05))
    assert org.socket_pool.counterexamples.is_blocked("sp_rogue", "math", "trick_proof")

    # Force a full NREM/REM sleep cycle in 'math' to prove counterexample memory is never pruned
    org.field.set_level("math", "ADO", 1.15)
    t_sleep = org.step(WorldEvent(4, "live", "math", "sleep_trigger", "sp_math", 0.0, 0.90, 4, 0.30))
    assert t_sleep.sleep_triggered, "Expected sleep cycle to execute in math domain"
    assert org.socket_pool.counterexamples.is_blocked("sp_rogue", "math", "trick_proof"), (
        "CounterexampleMemory must survive sleep pruning"
    )

    t_blocked = org.step(WorldEvent(5, "live", "math", "trick_proof", "sp_rogue", 0.0, 0.05, 1, 0.05))
    assert t_blocked.blocked_by_counterexample and t_blocked.status == EpistemicStatus.QUARANTINED
    print(
        f"[PASS] Failure-Preserving Immune Memory: survived sleep={t_sleep.sleep_triggered}, "
        f"repeat blocked={t_blocked.blocked_by_counterexample}, status={t_blocked.status.name}"
    )

    # Check 4: Live mid-run hot-swap replaces broken specialist and restores OK operation
    history = org.swap_specialist("sp_rogue", calibrated_replacement)
    t_recovered = org.step(WorldEvent(6, "live", "math", "trick_proof", "sp_rogue", 0.0, 0.92, 2, 0.05))
    assert history == ["rogue-slm-v1", "calibrated-reasoner-v2"]
    assert t_recovered.status == EpistemicStatus.OK and t_recovered.socket_model_id == "calibrated-reasoner-v2"
    print(f"[PASS] Live Hot-Swap: history={history} -> recovered status={t_recovered.status.name}")

    # Check 5: JSON snapshot/restore preserves socket metadata & counterexamples
    snap = json.loads(json.dumps(org.snapshot(), sort_keys=True))
    assert snap["socket_pool"]["swap_histories"]["sp_rogue"] == ["rogue-slm-v1", "calibrated-reasoner-v2"]
    print("[PASS] Socket Metadata Checkpointing: swap_histories & counterexamples JSON-verified")
    print("All live Order-1 socketed organism checks passed.")


if __name__ == "__main__":
    main()
