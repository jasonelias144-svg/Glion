"""Verification suite for Hierarchical Cross-Order Credit Assignment (Order-3 -> Order-2 -> Order-1)."""

from __future__ import annotations

from fractal_chem import FractalNode, OrderNSystem


def run_verification() -> None:
    # Build Order-2 Cluster A (slm_A1 wins strongly; slm_A2 loses)
    slm_a1 = FractalNode("slm_A1", "cluster_A", lambda q: ("winning_proof", 0.96))
    slm_a2 = FractalNode("slm_A2", "cluster_A", lambda q: ("weak_guess", 0.30))
    cluster_a = OrderNSystem("cluster_A", order=2, children={"slm_A1": slm_a1, "slm_A2": slm_a2})

    # Build Order-2 Cluster B (slm_B1 wins LOCALLY inside B, but Cluster B loses to Cluster A at Order-3!)
    slm_b1 = FractalNode("slm_B1", "cluster_B", lambda q: ("local_win_only", 0.72))
    slm_b2 = FractalNode("slm_B2", "cluster_B", lambda q: ("weak_b", 0.25))
    cluster_b = OrderNSystem("cluster_B", order=2, children={"slm_B1": slm_b1, "slm_B2": slm_b2})

    # Wrap both in Order-3 Meta-System
    meta = OrderNSystem("meta_ai", order=3, children={"cluster_A": cluster_a, "cluster_B": cluster_b})
    meta.internal_field.set_level(meta.internal_domain, "DA", 0.35, sync_baseline=True)

    # 1. Forward pass: Cluster A -> slm_A1 wins at Order-3
    ans, score, _ = meta("solve theorem")
    assert "slm_A1" in ans and score > 0.0
    # Note: slm_B1 won locally inside Cluster B, so its local trace is > 0, BUT cluster_B's Order-2 trace is 0!
    assert slm_b1.credit.eligibility > 0.0 and cluster_b.credit.eligibility == 0.0

    # 2. Macro DA burst at Order-3 -> ONLY slm_A1 is reinforced; slm_A2 and slm_B1 get ZERO freeloading credit!
    deltas_up = meta.deliver_macro_reward(da_level=1.20)
    assert deltas_up["slm_A1"] > 0.0
    assert deltas_up["slm_A2"] == 0.0
    assert deltas_up["slm_B1"] == 0.0 and deltas_up["slm_B2"] == 0.0
    print(f"[PASS] Macro DA burst: { {k: round(v, 4) for k, v in deltas_up.items()} }")

    # 3. Macro DA dip below tonic baseline -> ONLY slm_A1 is selectively depressed; innocent peers untouched!
    w_before_dip = slm_a1.specialist.memory_weight
    deltas_down = meta.deliver_macro_reward(da_level=0.05)
    assert deltas_down["slm_A1"] < 0.0
    assert slm_a1.specialist.memory_weight < w_before_dip
    assert deltas_down["slm_A2"] == 0.0 and deltas_down["slm_B1"] == 0.0
    print(f"[PASS] Macro DA dip:   { {k: round(v, 4) for k, v in deltas_down.items()} }")
    print("All hierarchical cross-order credit assignment checks passed.")


if __name__ == "__main__":
    run_verification()
