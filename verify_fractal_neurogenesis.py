"""End-to-end 3-Order fractal verification: Order-2 membrane breach triggers Order-3 spawning a new Order-2 cluster."""

from __future__ import annotations

from fractal_chem import FractalNode, OrderNSystem


def build_fresh_order2_cluster(cluster_id: str) -> OrderNSystem:
    """Factory that constructs a complete Order-2 cluster wrapping two capable Order-1 models."""
    slm_1 = FractalNode(f"{cluster_id}_slm1", cluster_id, lambda q: ("verified_solution", 0.92))
    slm_2 = FractalNode(f"{cluster_id}_slm2", cluster_id, lambda q: ("backup_solution", 0.78))
    return OrderNSystem(name=cluster_id, order=2, children={slm_1.name: slm_1, slm_2.name: slm_2})


def run_verification() -> None:
    # Build legacy failing Order-2 cluster (Order-1 SLMs returning sub-threshold scores)
    legacy_a = FractalNode("legacy_slm_a", "legacy_cluster", lambda q: ("weak_a", 0.25))
    legacy_b = FractalNode("legacy_slm_b", "legacy_cluster", lambda q: ("weak_b", 0.20))
    order2_legacy = OrderNSystem(
        name="legacy_cluster",
        order=2,
        children={legacy_a.name: legacy_a, legacy_b.name: legacy_b},
    )

    # Wrap inside an Order-3 Meta-System with cross-order neurogenesis enabled
    order3_meta = OrderNSystem(
        name="meta_ai",
        order=3,
        children={"legacy_cluster": order2_legacy},
        enable_neurogenesis=True,
    )

    # Verify geometric timescale separation: tau^(3) = 3 * tau^(2) = 9 * tau^(1)
    assert order3_meta.internal_field.taus["NE"] == 3.0 * order2_legacy.internal_field.taus["NE"]
    print(
        f"[PASS] Timescale separation: tau_NE Order-2={order2_legacy.internal_field.taus['NE']:.1f}, "
        f"Order-3={order3_meta.internal_field.taus['NE']:.1f}"
    )

    # Phase 1: Repeated failures inside Order-2 breach its GlialMembrane -> flood Order-3 macro bath -> spawn new Order-2 cluster!
    spawned = None
    for turn in range(1, 10):
        _ans, score, _macro = order3_meta("solve hard proof")
        cand = order3_meta.tick_neurogenesis(build_fresh_order2_cluster)
        o3_ne = order3_meta.internal_field.get(order3_meta.internal_domain, "NE")
        o3_ach = order3_meta.internal_field.get(order3_meta.internal_domain, "ACh")
        if cand is not None:
            spawned = cand
            print(
                f"[PASS] Turn {turn}: Order-2 membrane breached (Order-3 NE={o3_ne:.2f}, ACh={o3_ach:.2f}) "
                f"-> Order-3 spawned Order-2 cluster '{cand.candidate_id}' into shadow probation"
            )
            break
    assert spawned is not None

    # Phase 2: Shadow-evaluate the newly spawned Order-2 cluster until it matures into Order-3's live children
    order3_meta.internal_field.set_level(order3_meta.internal_domain, "DA", 0.90)
    for _ in range(3):
        transitions = order3_meta.evaluate_shadow_clusters("solve hard proof", {spawned.candidate_id: True})
    assert transitions[spawned.candidate_id] == "MATURE"
    assert spawned.candidate_id in order3_meta.children
    assert isinstance(order3_meta.children[spawned.candidate_id], OrderNSystem)
    assert order3_meta.children[spawned.candidate_id].order == 2
    print(f"[PASS] Maturation: Order-2 cluster '{spawned.candidate_id}' integrated into Order-3 children={list(order3_meta.children.keys())}")

    # Phase 3: Next query routes through Order-3 -> newly matured Order-2 cluster -> capable Order-1 SLM!
    ans, final_score, _ = order3_meta("solve hard proof")
    assert final_score > 0.40 and spawned.candidate_id in ans
    print(f"[PASS] Live 3-Order Execution: score={final_score:.2f}, output='{ans}'")
    print("All 3-Order fractal neurogenesis checks passed.")


if __name__ == "__main__":
    run_verification()
