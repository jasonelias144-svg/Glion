"""Verification Suite 41: Glion Auto-Pruning Bloat Governor & CLI --mode growth."""

from __future__ import annotations

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import BloatGovernor, DevelopmentalOrganism, GrowthTelemetryTracker, OrganismConfig


def main() -> None:
    org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    org.register_specialist("core_slm", CallableModelAdapter(lambda _p: ("ACTION: 5", 0.90), ModelCapability("slm-4b", "lightweight", 0.08)))
    org.register_specialist("sql_spec", CallableModelAdapter(lambda _p: ("ACTION: 250", 0.94), ModelCapability("sql-spec", "midweight", 0.22)))
    org.plan_cache["project:cluster"] = "auth=jwt,cache=redis"

    # Record a non-prunable immune counterexample that MUST survive bloat pruning
    org.socket_pool.counterexamples.record_failure(
        "rogue_slot", "planning", "HAZARD_TRAP: disable_containment", 0.99, 0.0, "trap"
    )

    s_healthy = GrowthTelemetryTracker.capture(org, "1.1.0", "myelinated", 1.00, 0.20, 0.01, 0.0, 1, 2, 1)

    # Inject synthetic bloat: 2 unused redundant specialists + 2 zero-hit noise reflexes at higher cost
    org.register_specialist("dup_unused_1", CallableModelAdapter(lambda _p: ("ACTION: x", 0.5), ModelCapability("dup-1", "midweight", 0.35)))
    org.register_specialist("dup_unused_2", CallableModelAdapter(lambda _p: ("ACTION: y", 0.5), ModelCapability("dup-2", "midweight", 0.35)))
    org.plan_cache["noise:dead_1"] = "unused_a"
    org.plan_cache["noise:dead_2"] = "unused_b"
    s_bloat = GrowthTelemetryTracker.capture(org, "1.1.0", "bloated", 1.00, 0.36, 0.02, 0.0, 2, 4, 1)

    assert GrowthTelemetryTracker.classify_regime(s_healthy, s_bloat) == "BLOAT_WARNING"

    # Enforce BloatGovernor -> prunes unused specialists & dead cache keys while preserving core & immune memory
    prune_rep = BloatGovernor.enforce(
        org,
        prev_snapshot=s_healthy,
        curr_snapshot=s_bloat,
        specialist_hits={"core_slm": 10, "sql_spec": 4, "dup_unused_1": 0, "dup_unused_2": 0},
        reflex_hits={"project:cluster": 5, "noise:dead_1": 0, "noise:dead_2": 0},
        protected_slots=("core_slm",),
    )
    assert prune_rep.triggered is True
    assert prune_rep.pruned_specialists == ["dup_unused_1", "dup_unused_2"]
    assert prune_rep.pruned_reflex_keys == ["noise:dead_1", "noise:dead_2"]
    assert prune_rep.counterexamples_before == 1 and prune_rep.counterexamples_after == 1
    assert org.socket_pool.has_socket("core_slm") and org.socket_pool.has_socket("sql_spec")
    assert "project:cluster" in org.plan_cache

    # Post-prune snapshot recovers to HEALTHY_MYELINATION with G_recovered > G_bloat
    s_recovered = GrowthTelemetryTracker.capture(org, "1.1.0", "post_prune", 1.00, 0.19, 0.01, 0.0, 1, 4, 1)
    assert s_recovered.developmental_index > s_bloat.developmental_index
    assert GrowthTelemetryTracker.classify_regime(s_bloat, s_recovered) == "HEALTHY_MYELINATION"

    print(
        f"[PASS] Glion Bloat Governor: pruned_specs={prune_rep.pruned_specialists} | "
        f"pruned_reflexes={prune_rep.pruned_reflex_keys} | "
        f"immune_preserved={prune_rep.counterexamples_after}/{prune_rep.counterexamples_before} | "
        f"G(bloat)={s_bloat.developmental_index:.2f} -> G(recovered)={s_recovered.developmental_index:.2f}"
    )
    print("All Glion Bloat Governor checks passed.")


if __name__ == "__main__":
    main()
