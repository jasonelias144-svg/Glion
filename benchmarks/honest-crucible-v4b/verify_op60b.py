"""End-to-end verifier for OP-60b (Nested Warm-Start + 10-Seed Two-Way Bootstrap, CC0-1.0)."""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path
from typing import Any, Dict

from op60b_nested import run_op60b

ROOT = Path(__file__).resolve().parent


def check_ast_no_leakage() -> None:
    forbidden = {"_hidden_states", "hidden_states", "true_sub", "true_meta"}
    for p in [
        ROOT / "honest_crucible_v4_op60" / "baselines.py",
        ROOT / "honest_crucible_v4_op60" / "myconet_v11_bias.py",
        ROOT / "honest_crucible_v4_op60" / "bayes_optimal.py",
    ]:
        tree = ast.parse(p.read_text(encoding="utf-8"), filename=p.name)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in forbidden:
                raise AssertionError(f"Leakage in {p.name}:{node.lineno}: .{node.attr}")
            if isinstance(node, ast.Name) and node.id in forbidden:
                raise AssertionError(f"Leakage in {p.name}:{node.lineno}: {node.id}")
    print("[PASS] AST leakage check: no contender reads hidden states.")


def score_preregistered_b1_b5(res: Dict[str, Any]) -> Dict[str, bool]:
    cis = res["paired_twoway_bootstrap_95ci_pct"]

    c_full_p = cis["MycoNet-Full+Bias - PerChannel-EMA+Bias"]
    c_core_p = cis["MycoNet-NoPriming-NoUltra+Bias - PerChannel-EMA+Bias"]
    b1 = (
        res["nested_dev_misses"] == 0
        and c_full_p["twoway_ci95_low_pct"] > 0.0
        and 0.60 <= c_full_p["mean_diff_pct"] <= 1.60
        and c_core_p["twoway_ci95_low_pct"] > 0.0
        and 0.40 <= c_core_p["mean_diff_pct"] <= 1.40
    )

    c_swap = cis["MycoNet-Full+Bias - MycoNet-SignOnly+Bias"]
    b2 = c_swap["twoway_ci95_low_pct"] > 0.0 and 0.20 <= c_swap["mean_diff_pct"] <= 0.85

    c_u1 = cis["MycoNet-Full+Bias - MycoNet-NoUltrastable+Bias"]
    c_u2 = cis["MycoNet-NoPriming+Bias - MycoNet-NoPriming-NoUltra+Bias"]
    b3 = (-0.15 <= c_u1["mean_diff_pct"] <= 0.35) and (-0.15 <= c_u2["mean_diff_pct"] <= 0.40)

    c_p = cis["MycoNet-Full+Bias - MycoNet-NoPriming+Bias"]
    b4 = -0.20 <= c_p["mean_diff_pct"] <= 0.20

    c_both = cis["MycoNet-Full+Bias - MycoNet-NoPriming-NoUltra+Bias"]
    b5 = -0.10 <= c_both["mean_diff_pct"] <= 0.45

    scores = {"B1": b1, "B2": b2, "B3": b3, "B4": b4, "B5": b5}
    for k, ok in scores.items():
        print(f"[{'PASS' if ok else 'MISS'}] Pre-registered {k}")
    return scores


def _strip_ephemeral(d: Dict[str, Any]) -> Dict[str, Any]:
    out = json.loads(json.dumps(d))
    out.pop("elapsed_seconds", None)
    out.pop("python_version", None)
    out.pop("numpy_version", None)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify OP-60b nested warm-start 10-seed benchmark.")
    parser.add_argument("--unit-only", action="store_true")
    parser.add_argument("--results", type=str, default=str(ROOT / "results_op60b.json"))
    args = parser.parse_args()

    check_ast_no_leakage()
    if args.unit_only:
        print("UNIT CHECKS PASSED.")
        return

    ref = json.loads(Path(args.results).read_text(encoding="utf-8"))
    fresh = run_op60b(dev_only=False)
    if _strip_ephemeral(fresh) != _strip_ephemeral(ref):
        raise AssertionError("Fresh OP-60b run did not reproduce results_op60b.json exactly!")
    print(f"[PASS] Exact deterministic reproduction of results_op60b.json ({fresh['elapsed_seconds']}s).")
    assert fresh["nested_dev_misses"] == 0, "Nested dev misses > 0!"
    print("[PASS] 0 nested dev misses across all 10 search seeds.")
    scores = score_preregistered_b1_b5(fresh)
    print(f"VERIFICATION COMPLETE: {sum(scores.values())}/{len(scores)} pre-registered predictions matched.")


if __name__ == "__main__":
    main()
