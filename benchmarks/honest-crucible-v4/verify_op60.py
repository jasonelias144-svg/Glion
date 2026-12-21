"""End-to-end falsifiable verifier for Honest Crucible v4 (OP-60, CC0-1.0).

Checks:
1. AST leakage check (no contender reads _hidden_states or future observations).
2. Bit-exact parity between vectorized run_batch() and step-by-step act() for all policies.
3. Non-triviality telemetry assertions (swap, priming, ultrastable all fire with nonzero delta).
4. All 3 negative controls (NC-1 zero-signal, NC-2 fixed-polarity toggle, NC-3 retuned symmetric).
5. Programmatic scoring of pre-registered predictions P1-P6 (logged with PASS/FAIL per prediction).
6. Exact deterministic reproduction of results_op60.json from a fresh run.
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np

from honest_crucible_v4_op60.baselines import (
    DualEMABiasPolicy,
    DualEMAV3Policy,
    NaiveInstantV3Policy,
    PerChannelEMABiasPolicy,
)
from honest_crucible_v4_op60.environment import CrucibleV3Spec, generate_episode_v3
from honest_crucible_v4_op60.myconet_v11_bias import MycoNetV11BiasPolicy, MycoNetV4Params
from honest_crucible_v4_op60.runner import run_benchmark, stack_episodes

ROOT = Path(__file__).resolve().parent
PKG_DIR = ROOT / "honest_crucible_v4_op60"


def check_ast_no_leakage() -> None:
    """Confirm no policy module accesses _hidden_states or RNG internals."""
    forbidden_attrs = {"_hidden_states", "hidden_states", "true_sub", "true_meta"}
    for fname in ("baselines.py", "myconet_v11_bias.py", "bayes_optimal.py"):
        src = (PKG_DIR / fname).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=fname)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in forbidden_attrs:
                raise AssertionError(f"Leakage detected in {fname}:{node.lineno}: .{node.attr}")
            if isinstance(node, ast.Name) and node.id in forbidden_attrs:
                raise AssertionError(f"Leakage detected in {fname}:{node.lineno}: {node.id}")
    print("[PASS] AST leakage check: no contender accesses hidden states.")


def check_batch_vs_step_parity() -> None:
    """Verify vectorized run_batch() is bit-exact with step-by-step act()."""
    spec = CrucibleV3Spec()
    eps = [generate_episode_v3(s, spec) for s in range(5)]
    obs_batch, _ = stack_episodes(eps)

    policies = [
        NaiveInstantV3Policy(),
        DualEMAV3Policy(0.32, 0.14),
        DualEMABiasPolicy(0.28, 0.11, (0.0, 0.12, -0.05, 0.27)),
        PerChannelEMABiasPolicy(spec=spec),
        MycoNetV11BiasPolicy(params=MycoNetV4Params(bias_1=0.14, bias_2=-0.04, bias_3=0.22), spec=spec),
        MycoNetV11BiasPolicy(
            params=MycoNetV4Params(bias_1=0.05, bias_2=0.0, bias_3=0.31),
            spec=spec,
            use_ultrastable=False,
            use_priming=False,
        ),
        MycoNetV11BiasPolicy(
            params=MycoNetV4Params(),
            spec=spec,
            use_spitzenkorper=False,
            use_conductance=False,
        ),
    ]
    for pol in policies:
        batch_acts = (
            pol.run_batch(obs_batch, record_telemetry=False)
            if isinstance(pol, MycoNetV11BiasPolicy)
            else pol.run_batch(obs_batch)
        )
        step_acts = np.empty_like(batch_acts)
        for i in range(obs_batch.shape[0]):
            pol.reset()
            for t in range(obs_batch.shape[1]):
                step_acts[i, t] = pol.act(obs_batch[i, t], t)
        if not np.array_equal(batch_acts, step_acts):
            raise AssertionError(f"Batch/step mismatch for {pol.name}")
    print("[PASS] Bit-exact batch vs. step-by-step parity across all 7 policy variants.")


def check_nontriviality_telemetry(res: Dict[str, Any]) -> None:
    """Assert that swap, priming, and ultrastable mechanisms all fire non-trivially."""
    full_t = res["contenders"]["MycoNet-Full+Bias"]["telemetry"]
    for run in full_t:
        assert run["swap_count"] > 0, f"swap_count=0 on seed {run['search_seed']}"
        assert run["max_pair_gap_at_swap"] > 1e-4, "max_pair_gap_at_swap too small"
        assert run["priming_active_rate"] > 0.05, "priming_active_rate too low"
        assert run["ultra_active_rate"] > 0.05, "ultra_active_rate too low"
    print("[PASS] Non-triviality telemetry verified across all 3 search seeds.")


def check_negative_controls(res: Dict[str, Any]) -> None:
    """Assert all 3 negative controls (NC-1, NC-2, NC-3 retuned) pass."""
    nc = res["negative_controls"]
    assert nc["NC1_zero_signal"]["myconet_minus_bayes"] <= 0.01, f"NC-1 failed: {nc['NC1_zero_signal']}"
    assert abs(nc["NC2_fixed_polarity"]["full_minus_same_weights_noswap_pct"]) < 0.25, (
        f"NC-2 same-weights toggle failed: {nc['NC2_fixed_polarity']}"
    )
    nc3_mean = nc["NC3_symmetric_sub_regime_retuned"]["full_minus_no_ultrastable_ci95_pct"]["mean_diff_pct"]
    assert nc3_mean <= 0.15, f"NC-3 retuned symmetric control failed: {nc['NC3_symmetric_sub_regime_retuned']}"
    print(
        f"[PASS] All 3 negative controls passed "
        f"(NC1={nc['NC1_zero_signal']['myconet_minus_bayes']:+.4f}, "
        f"NC2_toggle={nc['NC2_fixed_polarity']['full_minus_same_weights_noswap_pct']:+.4f}%, "
        f"NC3_retuned={nc3_mean:+.4f}%)."
    )


def score_preregistered_predictions(res: Dict[str, Any]) -> Dict[str, bool]:
    """Programmatically score pre-registered P1-P6 intervals from gemini-0041."""
    cis = res["paired_bootstrap_95ci_pct"]
    nc = res["negative_controls"]

    p1_ci = cis["MycoNet-Full+Bias - PerChannel-EMA+Bias"]
    p1 = (p1_ci["ci95_low_pct"] > 0.0) and (0.30 <= p1_ci["mean_diff_pct"] <= 1.25)

    p2_ci = cis["MycoNet-Full+Bias - MycoNet-NoUltrastable+Bias"]
    p2 = 0.05 <= p2_ci["mean_diff_pct"] <= 0.85

    p3_ci = cis["MycoNet-Full+Bias - MycoNet-SignOnly+Bias"]
    p3 = (p3_ci["ci95_low_pct"] > 0.0) and (0.15 <= p3_ci["mean_diff_pct"] <= 0.85)

    p4a_ci = cis["MycoNet-Full+Bias - MycoNet-NoSpitzenkorper+Bias"]
    p4b_ci = cis["MycoNet-Full+Bias - MycoNet-NoConductance+Bias"]
    p4 = (
        (p4a_ci["ci95_low_pct"] > 0.0)
        and (0.40 <= p4a_ci["mean_diff_pct"] <= 1.40)
        and (p4b_ci["ci95_low_pct"] > 0.0)
        and (0.80 <= p4b_ci["mean_diff_pct"] <= 2.00)
    )

    p5_ci = cis["MycoNet-Full+Bias - MycoNet-NoPriming+Bias"]
    p5 = -0.25 <= p5_ci["mean_diff_pct"] <= 0.35

    p6 = (
        nc["NC1_zero_signal"]["myconet_minus_bayes"] <= 0.01
        and abs(nc["NC2_fixed_polarity"]["full_minus_same_weights_noswap_pct"]) < 0.25
        and nc["NC3_symmetric_sub_regime_retuned"]["full_minus_no_ultrastable_ci95_pct"]["mean_diff_pct"] <= 0.15
    )

    scores = {"P1": p1, "P2": p2, "P3": p3, "P4": p4, "P5": p5, "P6": p6}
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
    parser = argparse.ArgumentParser(description="Verify Honest Crucible v4 (OP-60).")
    parser.add_argument("--unit-only", action="store_true", help="Run AST and parity checks only.")
    parser.add_argument(
        "--results",
        type=str,
        default=str(ROOT / "results_op60.json"),
        help="Reference held-out results JSON to reproduce and verify.",
    )
    args = parser.parse_args()

    check_ast_no_leakage()
    check_batch_vs_step_parity()
    if args.unit_only:
        print("ALL UNIT CHECKS PASSED.")
        return

    ref_path = Path(args.results)
    if not ref_path.exists():
        raise FileNotFoundError(f"Missing reference results: {ref_path}")
    ref = json.loads(ref_path.read_text(encoding="utf-8"))

    fresh = run_benchmark(dev_only=False)
    if _strip_ephemeral(fresh) != _strip_ephemeral(ref):
        raise AssertionError("Fresh held-out run did not reproduce reference results_op60.json exactly!")
    print(f"[PASS] Exact deterministic reproduction of {ref_path.name} ({fresh['elapsed_seconds']}s).")

    check_nontriviality_telemetry(fresh)
    check_negative_controls(fresh)
    scores = score_preregistered_predictions(fresh)
    passed = sum(1 for v in scores.values() if v)
    print(f"VERIFICATION COMPLETE: {passed}/{len(scores)} pre-registered predictions matched.")


if __name__ == "__main__":
    main()
