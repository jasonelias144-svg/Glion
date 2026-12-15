"""Verification suite: Bottom-up developmental growth from Layer 1 -> Layer 2 -> Layer 3."""

from __future__ import annotations

from fractal_chem import GrowthPhase, LayerGrowthController


def run_verification() -> None:
    # Layer 1 developmental cycle
    l1 = LayerGrowthController(order=1)

    # Phase 1: Horizontal expansion until Chklovskii wiring-economy saturation
    while l1.phase == GrowthPhase.HORIZONTAL_EXPANSION:
        snap = l1.step(demand_active=True)
    n_sat = snap.node_count
    eta_peak = snap.horizontal_efficiency
    assert n_sat == 5 or n_sat == 6, f"Expected horizontal saturation at 5-6 nodes, got {n_sat}"

    # Phase 2 & 3: Glial pruning + Hebbian co-activation splits layer into 2 task-specific modules
    half = n_sat // 2
    group_a = set(l1.topology.nodes[:half])
    group_b = set(l1.topology.nodes[half:])
    total_pruned = 0
    for _ in range(15):
        snap = l1.step(coactive_groups=[group_a, group_b])
        total_pruned += snap.edges_pruned
        if l1.phase == GrowthPhase.SYSTEM_COORDINATION:
            break

    assert l1.phase == GrowthPhase.SYSTEM_COORDINATION
    assert snap.module_count == 2
    assert snap.modularity_q >= 0.35

    # Phase 4 & 5: Sustained inter-module NE/ADO stress triggers vertical emergence of Layer 2
    snap_v1 = l1.step(inter_module_stress=0.85)
    assert snap_v1.emerged_layer_order is None
    snap_v2 = l1.step(inter_module_stress=0.88)
    assert snap_v2.phase == GrowthPhase.VERTICAL_EMERGENCE
    assert snap_v2.emerged_layer_order == 2
    assert l1.upper_membrane is not None

    print(
        f"[PASS] Layer 1 -> Layer 2: saturated at N*={n_sat} (eta={eta_peak:.3f}), "
        f"pruned={total_pruned} weak edges, modularity Q={snap_v2.modularity_q:.3f} "
        f"({snap_v2.module_count} modules) -> nucleated Order-{snap_v2.emerged_layer_order} + HomeostaticMembrane"
    )

    # Seed Layer 2 with the emerged modules and verify recursive upward growth to Layer 3
    l2 = LayerGrowthController(order=2, wiring_cost_c=0.10, wiring_exponent_alpha=1.80)
    while l2.phase == GrowthPhase.HORIZONTAL_EXPANSION:
        s2 = l2.step(demand_active=True)
    m2_half = len(l2.topology.nodes) // 2
    g2_a = set(l2.topology.nodes[:m2_half])
    g2_b = set(l2.topology.nodes[m2_half:])
    for _ in range(15):
        s2 = l2.step(coactive_groups=[g2_a, g2_b])
        if l2.phase == GrowthPhase.SYSTEM_COORDINATION:
            break
    l2.step(inter_module_stress=0.90)
    s2_final = l2.step(inter_module_stress=0.92)
    assert s2_final.emerged_layer_order == 3

    print(
        f"[PASS] Layer 2 -> Layer 3: saturated at N*={s2_final.node_count}, "
        f"Q={s2_final.modularity_q:.3f} ({s2_final.module_count} meta-modules) "
        f"-> nucleated Order-{s2_final.emerged_layer_order} executive coordinator"
    )
    print("All developmental layer-growth checks passed.")


if __name__ == "__main__":
    run_verification()
