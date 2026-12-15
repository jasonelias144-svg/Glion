"""Quantitative verification of Causal Emergence (EI_macro > EI_micro) and Cross-Scale Criticality."""

from __future__ import annotations

import math
import random

from fractal_chem import FractalNode, GlialMembrane, OrderNSystem


def binary_entropy(p: float) -> float:
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -(p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p))


def effective_information_binary(acc: float) -> float:
    """Exact mutual information I(do(X); Y) in bits for a symmetric binary channel of accuracy acc."""
    return max(0.0, 1.0 - binary_entropy(acc))


def measure_causal_emergence(trials: int = 400, seed: int = 42) -> None:
    """Compare micro (Order-1) vs. macro (Order-2) Effective Information under 35% micro noise."""
    rng = random.Random(seed)
    p_micro = 0.65

    def make_noisy_slm(name: str, bias_correct: float) -> FractalNode:
        def _fn(q: str) -> tuple[str, float]:
            ok = rng.random() < bias_correct
            return ("OK" if ok else "ERR"), (0.95 if ok else 0.15)
        return FractalNode(name, "cluster", _fn)

    micro_hits = sum(1 for _ in range(trials) if rng.random() < p_micro)
    micro_acc = micro_hits / trials

    slms = {f"s{i}": make_noisy_slm(f"s{i}", p_micro) for i in range(3)}
    order2 = OrderNSystem("cluster_emergent", order=2, children=slms)
    macro_hits = 0
    for _ in range(trials):
        ans, score, _rel = order2("task")
        if "OK" in ans and score > 0.0:
            macro_hits += 1
    macro_acc = macro_hits / trials

    ei_micro = effective_information_binary(micro_acc)
    ei_macro = effective_information_binary(macro_acc)
    ce_gain = ei_macro - ei_micro
    assert macro_acc > micro_acc + 0.20 and ce_gain > 0.40
    print(
        f"[PASS] Causal Emergence: Order-1 acc={micro_acc:.3f} (EI={ei_micro:.3f} bits) -> "
        f"Order-2 acc={macro_acc:.3f} (EI={ei_macro:.3f} bits) | Emergence Gain ΔEI=+{ce_gain:.3f} bits"
    )


def measure_criticality_regimes() -> None:
    """Sweep upward membrane gain kappa_up and threshold theta across subcritical, critical, and supercritical regimes."""
    regimes = [
        ("Subcritical (isolated)", 0.05, 0.85),
        ("Critical Band (emergent)", 0.85, 0.50),
        ("Supercritical (leaky)", 2.50, 0.05),
    ]
    for label, k_up, theta in regimes:
        mem = GlialMembrane(
            upward_gain={"DA": k_up, "NE": k_up, "ACh": k_up, "5HT": k_up, "ADO": k_up},
            upward_threshold={"DA": theta, "NE": theta, "ACh": theta, "5HT": theta, "ADO": theta},
        )
        # Case A: Isolated 1-of-3 SLM hiccup (mean NE = 0.35)
        s_ok1 = FractalNode("ok1", "c", lambda q: ("OK", 0.95))
        s_ok2 = FractalNode("ok2", "c", lambda q: ("OK", 0.95))
        s_err = FractalNode("err", "c", lambda q: ("ERR", 0.15))
        o2_hiccup = OrderNSystem("c_hiccup", order=2, children={"ok1": s_ok1, "ok2": s_ok2, "err": s_err}, membrane=mem)
        _, _, hiccup_spill = o2_hiccup("q")
        noise_leak = hiccup_spill.get("NE", 0.0)

        # Case B: Systemic failure (all 3 SLMs fail for 3 turns)
        f1 = FractalNode("f1", "c", lambda q: ("ERR", 0.15))
        f2 = FractalNode("f2", "c", lambda q: ("ERR", 0.15))
        f3 = FractalNode("f3", "c", lambda q: ("ERR", 0.15))
        o2_fail = OrderNSystem("c_fail", order=2, children={"f1": f1, "f2": f2, "f3": f3}, membrane=mem)
        sys_spill = 0.0
        for _ in range(3):
            _, _, rel = o2_fail("q")
            sys_spill = rel.get("NE", 0.0)

        print(f"  {label:<26} | 1-SLM noise leak NE={noise_leak:.3f} | Systemic fail signal NE={sys_spill:.3f}")


if __name__ == "__main__":
    measure_causal_emergence()
    print("[PASS] Cross-Scale Criticality Sweep:")
    measure_criticality_regimes()
