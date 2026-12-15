"""Verification suite for universal Order-1 sockets, heterogeneous tiers, and live hot-swapping."""

from __future__ import annotations

from fractal_chem import (
    CallableModelAdapter,
    FractalNode,
    HotSwappableSocket,
    ModelCapability,
    OrderNSystem,
)


def run_verification() -> None:
    # 1. Define a lightweight 3B local SLM and a heavyweight frontier model behind the SAME interface
    local_3b = CallableModelAdapter(
        fn=lambda q: ("local_3b_draft", 0.35),
        capability=ModelCapability(model_id="qwen3-4b-local", tier="lightweight", metabolic_cost=0.08, max_context=8192),
    )
    frontier_xl = CallableModelAdapter(
        fn=lambda q: ("frontier_deep_proof", 0.96),
        capability=ModelCapability(model_id="frontier-reasoner-xl", tier="frontier", metabolic_cost=0.50, max_context=128000),
    )

    # 2. Plug lightweight model into a HotSwappableSocket inside an Order-2 cluster
    socket = HotSwappableSocket(local_3b)
    node_a = FractalNode("primary_slot", "math_cluster", socket)
    node_b = FractalNode("helper_slot", "math_cluster", CallableModelAdapter(
        fn=lambda q: ("local_helper", 0.30),
        capability=ModelCapability(model_id="nanbeige-3b-local", tier="lightweight", metabolic_cost=0.08),
    ))
    cluster = OrderNSystem("math_cluster", order=2, children={"primary": node_a, "helper": node_b})

    # Turn 1: Lightweight model fails -> low ADO metabolic cost, high NE surprise
    ans1, score1, _ = cluster("prove Riemann lemma")
    ado_after_light = cluster.internal_field.get(cluster.internal_domain, "ADO")
    assert "local" in ans1 and score1 == 0.0 and ado_after_light < 0.15
    print(f"[PASS] Lightweight slot ({socket.capability.model_id}): score={score1:.2f}, internal ADO={ado_after_light:.3f}")

    # 3. Hot-swap the exact same Order-1 socket to a frontier model without rebuilding the cluster!
    socket.swap(frontier_xl)
    ans2, score2, _ = cluster("prove Riemann lemma")
    ado_after_frontier = cluster.internal_field.get(cluster.internal_domain, "ADO")
    assert "frontier_deep_proof" in ans2 and score2 > 0.40
    assert ado_after_frontier > ado_after_light * 2.5
    assert socket.swap_history == ["qwen3-4b-local", "frontier-reasoner-xl"]
    print(
        f"[PASS] Hot-swapped slot ({socket.capability.model_id}): score={score2:.2f}, "
        f"internal ADO={ado_after_frontier:.3f}, history={socket.swap_history}"
    )
    print("All universal Order-1 socket and hot-swap checks passed.")


if __name__ == "__main__":
    run_verification()
