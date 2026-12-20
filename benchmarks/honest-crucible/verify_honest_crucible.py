#!/usr/bin/env python3
"""Verifier for the Honest Crucible benchmark (CC0-1.0).

Recomputes every number from the seeds, verifies zero regime leakage (static AST
audit + counterfactual regime-swap invariance + negative-control checks), writes
results JSON, and prints its SHA-256.

Usage:
    python3 verify_honest_crucible.py            # Dev fit (0..99) + Held-out test (1000..1999)
    python3 verify_honest_crucible.py --dev-only # Dev fit & eval on seeds 0..99 ONLY
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np

from honest_crucible.environment import CrucibleSpec, generate_episode
from honest_crucible.runner import (
    bootstrap_diff_ci,
    bootstrap_fraction_ci,
    check_regime_swap_invariance,
    evaluate_policy,
    fit_all_contenders_on_dev,
    run_negative_control_checks,
    run_static_act_leakage_audit,
)

DEV_SEEDS = list(range(0, 100))
TEST_SEEDS = list(range(1000, 2000))


def run_verification(dev_only: bool = False, out_path: Path | None = None) -> Dict[str, Any]:
    spec = CrucibleSpec()
    pkg_dir = Path(__file__).resolve().parent / "honest_crucible"

    # 1. Static AST audit & negative-control checks (Rule 2 & Rule 3)
    ast_audit = run_static_act_leakage_audit(pkg_dir)
    if not ast_audit["passed"]:
        raise RuntimeError(f"Static leakage audit failed: {ast_audit['violations']}")

    neg_controls = run_negative_control_checks(spec)
    if not all(neg_controls.values()):
        raise RuntimeError(f"Negative control check failed: {neg_controls}")

    # 2. Generate dev episodes (0..99) and fit contenders strictly on dev
    dev_episodes = [generate_episode(s, spec) for s in DEV_SEEDS]
    contenders, fit_meta = fit_all_contenders_on_dev(dev_episodes, spec)

    # 3. Runtime counterfactual regime-swap invariance check for EVERY contender
    probe_ep = dev_episodes[0]
    invariance: Dict[str, bool] = {}
    for pol in contenders:
        ok = check_regime_swap_invariance(pol, probe_ep)
        invariance[pol.name] = ok
        if not ok:
            raise RuntimeError(f"Regime-swap invariance FAILED for {pol.name}")

    # 4. Evaluate on target split (dev-only OR held-out test seeds 1000..1999)
    eval_seeds = DEV_SEEDS if dev_only else TEST_SEEDS
    eval_split = "dev_0_99" if dev_only else "test_1000_1999"
    eval_episodes = dev_episodes if dev_only else [generate_episode(s, spec) for s in eval_seeds]

    raw_scores: Dict[str, np.ndarray] = {}
    for pol in contenders:
        raw_scores[pol.name] = evaluate_policy(pol, eval_episodes, spec)

    bayes_scores = raw_scores["Bayes-Optimal-Ceiling"]
    rows = []
    for pol in contenders:
        stats = bootstrap_fraction_ci(raw_scores[pol.name], bayes_scores, n_boot=2000, boot_seed=2026)
        rows.append(
            {
                "name": pol.name,
                "param_count": int(pol.param_count),
                "dev_updates": int(pol.dev_updates),
                **stats,
            }
        )

    # 5. Pairwise distinguishability checks (Depths 2,3,4 vs Depth 1; Ablations vs MycoNet Full)
    depth_comparisons = {}
    for d in (2, 3, 4):
        key = f"Nested-Depth-{d}_vs_Nested-Depth-1"
        depth_comparisons[key] = bootstrap_diff_ci(
            raw_scores[f"Nested-Depth-{d}"],
            raw_scores["Nested-Depth-1"],
            bayes_scores,
        )
    depth_comparisons["Nested-Depth-3_vs_Nested-Depth-2"] = bootstrap_diff_ci(
        raw_scores["Nested-Depth-3"],
        raw_scores["Nested-Depth-2"],
        bayes_scores,
    )
    depth_comparisons["Nested-Depth-3_vs_Nested-Depth-4"] = bootstrap_diff_ci(
        raw_scores["Nested-Depth-3"],
        raw_scores["Nested-Depth-4"],
        bayes_scores,
    )

    myco_comparisons = {}
    for abl in (
        "MycoNet-Abl-NoShuttle",
        "MycoNet-Abl-NoPriming",
        "MycoNet-Abl-NoUltrastable",
        "MycoNet-Abl-NoSpitzenkorper",
        "MycoNet-Abl-NoConductance",
    ):
        myco_comparisons[f"MycoNet-v1.1-Full_minus_{abl}"] = bootstrap_diff_ci(
            raw_scores["MycoNet-v1.1-Full"],
            raw_scores[abl],
            bayes_scores,
        )

    payload: Dict[str, Any] = {
        "benchmark": "honest-crucible-v1",
        "license": "CC0-1.0",
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "spec": spec.__dict__,
            "dev_seeds": [DEV_SEEDS[0], DEV_SEEDS[-1], len(DEV_SEEDS)],
            "eval_split": eval_split,
            "eval_seeds": [eval_seeds[0], eval_seeds[-1], len(eval_seeds)],
        },
        "audits": {
            "static_ast_leakage": ast_audit,
            "negative_controls": neg_controls,
            "regime_swap_invariance_all_passed": all(invariance.values()),
            "contenders_verified": len(invariance),
        },
        "fit_metadata": fit_meta,
        "results": rows,
        "pairwise_comparisons": {
            "nested_depths": depth_comparisons,
            "myconet_ablations": myco_comparisons,
        },
    }

    target = out_path or (
        Path(__file__).resolve().parent
        / ("results_dev.json" if dev_only else "results.json")
    )
    serialized = json.dumps(payload, indent=2, sort_keys=False) + "\n"
    target.write_text(serialized, encoding="utf-8")
    digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    print(f"=== HONEST CRUCIBLE VERIFICATION ({eval_split}) ===")
    print(f"Python {platform.python_version()} | NumPy {np.__version__}")
    print(
        f"Audits: AST_clean={ast_audit['passed']} | "
        f"neg_controls={all(neg_controls.values())} | "
        f"regime_swap_invariance={all(invariance.values())} ({len(invariance)}/{len(invariance)})"
    )
    print(f"{'Contender':28s} | {'Params':>6s} | {'Upd':>4s} | {'Utility':>8s} | {'% Bayes':>8s} | {'95% CI (% Bayes)':>19s}")
    print("-" * 88)
    for r in rows:
        print(
            f"{r['name']:28s} | {r['param_count']:6d} | {r['dev_updates']:4d} | "
            f"{r['mean_utility']:8.4f} | {100.0 * r['frac_of_bayes']:7.2f}% | "
            f"[{100.0 * r['frac_ci95_low']:6.2f}%, {100.0 * r['frac_ci95_high']:6.2f}%]"
        )
    print("-" * 88)
    print(f"Results written to: {target.name}")
    print(f"SHA-256 ({target.name}): {digest}")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify Honest Crucible benchmark.")
    parser.add_argument(
        "--dev-only",
        action="store_true",
        help="Run development evaluation on seeds 0..99 only (do NOT touch test seeds 1000..1999).",
    )
    args = parser.parse_args()
    run_verification(dev_only=args.dev_only)


if __name__ == "__main__":
    main()
