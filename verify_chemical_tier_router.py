"""Verification Suite 16: ChemicalTierRouter automatic tier escalation, ADO throttling, immune failover, and reflex bypass."""

from __future__ import annotations

from fractal_chem import (
    CallableModelAdapter,
    ChemicalTierRouter,
    EpistemicStatus,
    ModelCapability,
)
from sim_env import DevelopmentalOrganism, OrganismConfig


def main() -> None:
    org = DevelopmentalOrganism(domains=["math", "code"], config=OrganismConfig())
    router = ChemicalTierRouter()

    slm_fast = CallableModelAdapter(
        fn=lambda q: (f"fast({q})", 0.85),
        capability=ModelCapability(model_id="qwen3-4b", tier="lightweight", metabolic_cost=0.08),
    )
    mid_balanced = CallableModelAdapter(
        fn=lambda q: (f"mid({q})", 0.89),
        capability=ModelCapability(model_id="mid-14b", tier="midweight", metabolic_cost=0.25),
    )
    frontier_xl = CallableModelAdapter(
        fn=lambda q: (f"frontier({q})", 0.95),
        capability=ModelCapability(model_id="frontier-xl", tier="frontier", metabolic_cost=0.60),
    )

    org.register_specialist("math_slm", slm_fast)
    org.register_specialist("math_mid", mid_balanced)
    org.register_specialist("math_frontier", frontier_xl)
    candidates = ["math_slm", "math_mid", "math_frontier"]

    # 1. Calm baseline -> lightweight SLM wins on metabolic efficiency
    d_calm = router.select("math", "routine_sum", candidates, org.field, org.socket_pool, org.immune_guard, org.plan_cache)
    assert d_calm.selected_specialist_id == "math_slm" and d_calm.selected_tier == "lightweight"
    print(f"[PASS] Calm Regime: routed={d_calm.selected_specialist_id} ({d_calm.selected_tier}, score={d_calm.score:.3f})")

    # 2. High NE + ACh surprise -> automatic escalation to frontier socket
    org.field.set_level("math", "NE", 1.25)
    org.field.set_level("math", "ACh", 1.15)
    org.field.set_level("math", "ADO", 0.05)
    d_esc = router.select("math", "novel_proof", candidates, org.field, org.socket_pool, org.immune_guard, org.plan_cache)
    assert d_esc.selected_specialist_id == "math_frontier" and d_esc.selected_tier == "frontier"
    print(
        f"[PASS] Surprise Escalation: routed={d_esc.selected_specialist_id} ({d_esc.selected_tier}, "
        f"E={d_esc.escalation_pressure:.2f}, score={d_esc.score:.3f})"
    )

    # 3. High ADO metabolic fatigue -> throttles back down from frontier to lightweight SLM
    org.field.set_level("math", "NE", 0.30)
    org.field.set_level("math", "ACh", 0.30)
    org.field.set_level("math", "ADO", 1.10)
    d_fat = router.select("math", "heavy_query", candidates, org.field, org.socket_pool, org.immune_guard, org.plan_cache)
    assert d_fat.selected_specialist_id == "math_slm" and d_fat.selected_tier == "lightweight"
    print(
        f"[PASS] Fatigue Throttle: routed={d_fat.selected_specialist_id} ({d_fat.selected_tier}, "
        f"F={d_fat.fatigue_pressure:.2f}, score={d_fat.score:.3f})"
    )

    # 4. Immune failover: block math_frontier via CounterexampleMemory under surprise -> fails over to math_mid
    org.field.set_level("math", "NE", 1.25)
    org.field.set_level("math", "ACh", 1.15)
    org.field.set_level("math", "ADO", 0.05)
    org.socket_pool.counterexamples.record_failure("math_frontier", "math", "novel_proof", 0.96, 0.05)
    d_fail = router.select("math", "novel_proof", candidates, org.field, org.socket_pool, org.immune_guard, org.plan_cache)
    assert d_fail.selected_specialist_id == "math_mid" and d_fail.status == EpistemicStatus.OK
    print(f"[PASS] Immune Failover: frontier blocked -> cleanly routed to {d_fail.selected_specialist_id} ({d_fail.selected_tier})")

    # 5. Fail-closed quarantine when all candidates are blocked + reflex bypass when cached
    org.socket_pool.counterexamples.record_failure("math_mid", "math", "novel_proof", 0.90, 0.05)
    org.socket_pool.counterexamples.record_failure("math_slm", "math", "novel_proof", 0.90, 0.05)
    d_closed = router.select("math", "novel_proof", candidates, org.field, org.socket_pool, org.immune_guard, org.plan_cache)
    assert d_closed.selected_specialist_id is None and d_closed.status == EpistemicStatus.QUARANTINED

    org.plan_cache["routine_sum"] = "compiled_reflex_sum"
    d_cache = router.select("math", "routine_sum", candidates, org.field, org.socket_pool, org.immune_guard, org.plan_cache)
    assert d_cache.cache_reflex_hit and d_cache.selected_tier == "reflex_cache"
    print(f"[PASS] Fail-Closed & Reflex Bypass: all_blocked={d_closed.status.name}, cache_hit={d_cache.cache_reflex_hit}")
    print("All ChemicalTierRouter checks passed.")


if __name__ == "__main__":
    main()
