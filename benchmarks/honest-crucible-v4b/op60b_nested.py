"""OP-60b Follow-Up: Nested Warm-Start + 10-Seed Two-Way Bootstrap (CC0-1.0).

Addresses claude-0061's nested search-error finding without altering any frozen
OP-60 policy physics or CrucibleV3Spec environment:
1. Warm-starts each superset variant on dev 0..99 at its nested subset's best
   parameters (with disabled gains set to 0.0), within the exact same 240-trial
   total budget per variant, asserting 0 nested dev misses across all 10 seeds.
2. Runs 10 search seeds (101, 202, ..., 1010) and computes BOTH episode-only
   and two-way (seed + episode) paired bootstrap 95% CIs (2,000 resamples).
3. Evaluates on fresh untouched held-out block 9000..9999 (leaving 11000..11999
   for independent verification).
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

from honest_crucible_v4_op60.baselines import BIAS_BOUNDS, PerChannelEMABiasPolicy
from honest_crucible_v4_op60.bayes_optimal import BayesOptimalV3Policy
from honest_crucible_v4_op60.environment import CrucibleV3Spec, generate_episode_v3
from honest_crucible_v4_op60.myconet_v11_bias import MycoNetV11BiasPolicy, MycoNetV4Params
from honest_crucible_v4_op60.runner import eval_policy_batch, paired_bootstrap_ci, stack_episodes

DEV_SEEDS: Tuple[int, ...] = tuple(range(0, 100))
HELDOUT_SEEDS: Tuple[int, ...] = tuple(range(9000, 10000))
SEARCH_SEEDS: Tuple[int, ...] = (101, 202, 303, 404, 505, 606, 707, 808, 909, 1010)
TUNING_TRIALS: int = 240


def fit_myconet_warm_started(
    dev_obs: np.ndarray,
    dev_hidden: np.ndarray,
    spec: CrucibleV3Spec,
    *,
    use_conductance_swap: bool = True,
    use_priming: bool = True,
    use_ultrastable: bool = True,
    name: str,
    n_trials: int = TUNING_TRIALS,
    search_seed: int = 101,
    warm_starts: Sequence[MycoNetV4Params] = (),
) -> Tuple[MycoNetV11BiasPolicy, float]:
    """Tune a MycoNet+Bias variant on dev 0..99, starting from nested warm-starts.

    Every warm-start counts toward the exact n_trials budget (240 total evaluations).
    """
    rng = np.random.default_rng(search_seed)
    u_joint = spec.utility_matrix_joint()
    b1_lo, b1_hi = BIAS_BOUNDS[0]
    b2_lo, b2_hi = BIAS_BOUNDS[1]
    b3_lo, b3_hi = BIAS_BOUNDS[2]

    def eval_params(cand: MycoNetV4Params) -> float:
        pol = MycoNetV11BiasPolicy(
            params=cand,
            spec=spec,
            use_polarity_track=True,
            use_conductance_swap=use_conductance_swap,
            use_priming=use_priming,
            use_ultrastable=use_ultrastable,
            use_spitzenkorper=True,
            use_conductance=True,
            name=name,
            dev_updates=0,
        )
        acts = pol.run_batch(dev_obs, record_telemetry=False)
        return float(np.mean(u_joint[acts, dev_hidden]))

    initial_candidates: List[MycoNetV4Params] = [MycoNetV4Params()] + list(warm_starts)
    best_params = initial_candidates[0]
    best_score = eval_params(best_params)
    evals_used = 1
    for ws in initial_candidates[1:]:
        sc = eval_params(ws)
        evals_used += 1
        if sc > best_score:
            best_score = sc
            best_params = ws

    remaining = n_trials - evals_used
    n_global = (2 * remaining) // 3
    for i in range(remaining):
        if i < n_global:
            cand = MycoNetV4Params(
                spitz_momentum=float(rng.uniform(0.25, 0.88)),
                spitz_lateral_inh=float(rng.uniform(0.0, 0.35)),
                cond_reinforce=float(rng.uniform(0.05, 0.65)),
                cond_decay=float(rng.uniform(0.05, 0.50)),
                cond_weight=float(rng.uniform(0.05, 0.70)),
                prime_onset=float(rng.uniform(0.05, 0.75)),
                prime_decay=float(rng.uniform(0.04, 0.45)),
                prime_gain=float(rng.uniform(0.0, 0.65)) if use_priming else 0.0,
                shuttle_alpha=float(rng.uniform(0.04, 0.32)),
                shuttle_hysteresis=float(rng.uniform(0.01, 0.25)),
                ultra_viability_floor=float(rng.uniform(0.30, 0.85)),
                ultra_gain=float(rng.uniform(0.0, 0.75)) if use_ultrastable else 0.0,
                bias_1=float(rng.uniform(b1_lo, b1_hi)),
                bias_2=float(rng.uniform(b2_lo, b2_hi)),
                bias_3=float(rng.uniform(b3_lo, b3_hi)),
            )
        else:
            bp = best_params
            cand = MycoNetV4Params(
                spitz_momentum=float(np.clip(bp.spitz_momentum + rng.normal(0.0, 0.06), 0.25, 0.88)),
                spitz_lateral_inh=float(np.clip(bp.spitz_lateral_inh + rng.normal(0.0, 0.04), 0.0, 0.35)),
                cond_reinforce=float(np.clip(bp.cond_reinforce + rng.normal(0.0, 0.06), 0.05, 0.65)),
                cond_decay=float(np.clip(bp.cond_decay + rng.normal(0.0, 0.05), 0.05, 0.50)),
                cond_weight=float(np.clip(bp.cond_weight + rng.normal(0.0, 0.06), 0.05, 0.70)),
                prime_onset=float(np.clip(bp.prime_onset + rng.normal(0.0, 0.07), 0.05, 0.75)),
                prime_decay=float(np.clip(bp.prime_decay + rng.normal(0.0, 0.04), 0.04, 0.45)),
                prime_gain=float(np.clip(bp.prime_gain + rng.normal(0.0, 0.06), 0.0, 0.65)) if use_priming else 0.0,
                shuttle_alpha=float(np.clip(bp.shuttle_alpha + rng.normal(0.0, 0.03), 0.04, 0.32)),
                shuttle_hysteresis=float(np.clip(bp.shuttle_hysteresis + rng.normal(0.0, 0.025), 0.01, 0.25)),
                ultra_viability_floor=float(np.clip(bp.ultra_viability_floor + rng.normal(0.0, 0.06), 0.30, 0.85)),
                ultra_gain=float(np.clip(bp.ultra_gain + rng.normal(0.0, 0.07), 0.0, 0.75)) if use_ultrastable else 0.0,
                bias_1=float(np.clip(bp.bias_1 + rng.normal(0.0, 0.08), b1_lo, b1_hi)),
                bias_2=float(np.clip(bp.bias_2 + rng.normal(0.0, 0.06), b2_lo, b2_hi)),
                bias_3=float(np.clip(bp.bias_3 + rng.normal(0.0, 0.10), b3_lo, b3_hi)),
            )
        sc = eval_params(cand)
        if sc > best_score:
            best_score = sc
            best_params = cand

    pol = MycoNetV11BiasPolicy(
        params=best_params,
        spec=spec,
        use_polarity_track=True,
        use_conductance_swap=use_conductance_swap,
        use_priming=use_priming,
        use_ultrastable=use_ultrastable,
        use_spitzenkorper=True,
        use_conductance=True,
        name=name,
        dev_updates=n_trials,
    )
    return pol, best_score


def two_way_bootstrap_ci(
    diff_matrix_pct: np.ndarray,
    *,
    n_resamples: int = 2000,
    seed: int = 20261221,
) -> Dict[str, Any]:
    """Two-way paired bootstrap resampling BOTH search seeds (axis 0) and episodes (axis 1)."""
    rng = np.random.default_rng(seed)
    n_seeds, n_ep = diff_matrix_pct.shape
    seed_means = np.mean(diff_matrix_pct, axis=1)
    boot = np.empty(n_resamples, dtype=np.float64)
    for b in range(n_resamples):
        s_idx = rng.integers(0, n_seeds, size=n_seeds)
        e_idx = rng.integers(0, n_ep, size=n_ep)
        boot[b] = float(np.mean(diff_matrix_pct[s_idx][:, e_idx]))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {
        "mean_diff_pct": round(float(np.mean(diff_matrix_pct)), 4),
        "twoway_ci95_low_pct": round(float(lo), 4),
        "twoway_ci95_high_pct": round(float(hi), 4),
        "twoway_p_gt_zero": round(float(np.mean(boot > 0.0)), 4),
        "per_seed_mean_diffs_pct": [round(float(x), 4) for x in seed_means],
        "seed_min_pct": round(float(np.min(seed_means)), 4),
        "seed_max_pct": round(float(np.max(seed_means)), 4),
        "seed_sd_pct": round(float(np.std(seed_means, ddof=0)), 4),
        "seeds_gt_zero": int(np.sum(seed_means > 0.0)),
    }


def run_op60b(
    *,
    dev_only: bool = False,
    n_trials: int = TUNING_TRIALS,
    search_seeds: Sequence[int] = SEARCH_SEEDS,
) -> Dict[str, Any]:
    t0 = time.perf_counter()
    spec = CrucibleV3Spec()
    dev_obs, dev_hid = stack_episodes([generate_episode_v3(s, spec) for s in DEV_SEEDS])
    eval_seeds = DEV_SEEDS if dev_only else HELDOUT_SEEDS
    if dev_only:
        eval_obs, eval_hid = dev_obs, dev_hid
    else:
        eval_obs, eval_hid = stack_episodes([generate_episode_v3(s, spec) for s in eval_seeds])

    bayes_dev = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec), dev_obs, dev_hid, spec)))
    bayes_eval = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec), eval_obs, eval_hid, spec)))

    names = [
        "PerChannel-EMA+Bias",
        "MycoNet-NoPriming-NoUltra+Bias",
        "MycoNet-NoUltrastable+Bias",
        "MycoNet-NoPriming+Bias",
        "MycoNet-SignOnly+Bias",
        "MycoNet-Full+Bias",
    ]
    eval_mats: Dict[str, List[np.ndarray]] = {n: [] for n in names}
    dev_pcts: Dict[str, List[float]] = {n: [] for n in names}
    eval_pcts: Dict[str, List[float]] = {n: [] for n in names}
    nested_misses: List[Dict[str, Any]] = []

    for s_seed in search_seeds:
        # 1. Fair rival
        pol_perch = PerChannelEMABiasPolicy.fit_on_dev(dev_obs, dev_hid, spec, n_trials=n_trials, search_seed=s_seed)
        d_perch = float(np.mean(eval_policy_batch(pol_perch, dev_obs, dev_hid, spec)))

        # 2. Nested base: NoPriming-NoUltra+Bias (prime_gain=0, ultra_gain=0)
        pol_base, d_base = fit_myconet_warm_started(
            dev_obs, dev_hid, spec,
            use_conductance_swap=True, use_priming=False, use_ultrastable=False,
            name="MycoNet-NoPriming-NoUltra+Bias", n_trials=n_trials, search_seed=s_seed,
        )
        p_base_zero = dataclasses.replace(pol_base.params, prime_gain=0.0, ultra_gain=0.0)

        # 3. NoUltrastable+Bias warm-started from p_base_zero
        pol_nou, d_nou = fit_myconet_warm_started(
            dev_obs, dev_hid, spec,
            use_conductance_swap=True, use_priming=True, use_ultrastable=False,
            name="MycoNet-NoUltrastable+Bias", n_trials=n_trials, search_seed=s_seed,
            warm_starts=(p_base_zero,),
        )
        p_nou_zero = dataclasses.replace(pol_nou.params, ultra_gain=0.0)

        # 4. NoPriming+Bias warm-started from p_base_zero
        pol_nop, d_nop = fit_myconet_warm_started(
            dev_obs, dev_hid, spec,
            use_conductance_swap=True, use_priming=False, use_ultrastable=True,
            name="MycoNet-NoPriming+Bias", n_trials=n_trials, search_seed=s_seed,
            warm_starts=(p_base_zero,),
        )
        p_nop_zero = dataclasses.replace(pol_nop.params, prime_gain=0.0)

        # 5. SignOnly+Bias (not nested in swap, independent search)
        pol_sign, d_sign = fit_myconet_warm_started(
            dev_obs, dev_hid, spec,
            use_conductance_swap=False, use_priming=True, use_ultrastable=True,
            name="MycoNet-SignOnly+Bias", n_trials=n_trials, search_seed=s_seed,
        )

        # 6. Full+Bias warm-started from all three nested subsets
        pol_full, d_full = fit_myconet_warm_started(
            dev_obs, dev_hid, spec,
            use_conductance_swap=True, use_priming=True, use_ultrastable=True,
            name="MycoNet-Full+Bias", n_trials=n_trials, search_seed=s_seed,
            warm_starts=(p_base_zero, p_nou_zero, p_nop_zero),
        )

        # Verify 0 nested dev misses
        dev_map = {
            "MycoNet-NoPriming-NoUltra+Bias": d_base,
            "MycoNet-NoUltrastable+Bias": d_nou,
            "MycoNet-NoPriming+Bias": d_nop,
            "MycoNet-Full+Bias": d_full,
        }
        nested_pairs = [
            ("MycoNet-Full+Bias", "MycoNet-NoPriming+Bias"),
            ("MycoNet-Full+Bias", "MycoNet-NoUltrastable+Bias"),
            ("MycoNet-Full+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
            ("MycoNet-NoUltrastable+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
            ("MycoNet-NoPriming+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
        ]
        for sup, sub in nested_pairs:
            if dev_map[sub] > dev_map[sup] + 1e-12:
                nested_misses.append(
                    {"search_seed": s_seed, "superset": sup, "subset": sub, "dev_gap": dev_map[sup] - dev_map[sub]}
                )

        pols = [
            ("PerChannel-EMA+Bias", pol_perch, d_perch),
            ("MycoNet-NoPriming-NoUltra+Bias", pol_base, d_base),
            ("MycoNet-NoUltrastable+Bias", pol_nou, d_nou),
            ("MycoNet-NoPriming+Bias", pol_nop, d_nop),
            ("MycoNet-SignOnly+Bias", pol_sign, d_sign),
            ("MycoNet-Full+Bias", pol_full, d_full),
        ]
        for n, pol, d_sc in pols:
            ep_ev = eval_policy_batch(pol, eval_obs, eval_hid, spec)
            eval_mats[n].append(ep_ev)
            dev_pcts[n].append(round(100.0 * d_sc / bayes_dev, 4))
            eval_pcts[n].append(round(100.0 * float(np.mean(ep_ev)) / bayes_eval, 4))

    assert len(nested_misses) == 0, f"Nested dev misses detected: {nested_misses}"

    contenders: Dict[str, Any] = {}
    for n in names:
        mat = np.stack(eval_mats[n], axis=0)
        contenders[n] = {
            "dev_pct_mean": round(float(np.mean(dev_pcts[n])), 4),
            "eval_pct_mean": round(100.0 * float(np.mean(mat)) / bayes_eval, 4),
            "eval_seed_pcts": eval_pcts[n],
            "eval_seed_min_pct": round(float(np.min(eval_pcts[n])), 4),
            "eval_seed_max_pct": round(float(np.max(eval_pcts[n])), 4),
            "eval_seed_sd_pct": round(float(np.std(eval_pcts[n], ddof=0)), 4),
        }

    contrasts = [
        ("MycoNet-Full+Bias", "PerChannel-EMA+Bias"),
        ("MycoNet-NoPriming-NoUltra+Bias", "PerChannel-EMA+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-SignOnly+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-NoUltrastable+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-NoPriming+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
        ("MycoNet-NoPriming+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
        ("MycoNet-NoUltrastable+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
    ]
    paired_twoway: Dict[str, Any] = {}
    for a, b in contrasts:
        diff_mat = 100.0 * (np.stack(eval_mats[a], axis=0) - np.stack(eval_mats[b], axis=0)) / bayes_eval
        ep_only = paired_bootstrap_ci(np.mean(diff_mat, axis=0))
        tw = two_way_bootstrap_ci(diff_mat)
        tw["episode_only_ci95_low_pct"] = ep_only["ci95_low_pct"]
        tw["episode_only_ci95_high_pct"] = ep_only["ci95_high_pct"]
        paired_twoway[f"{a} - {b}"] = tw

    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "benchmark": "Honest-Crucible-v4-OP60b-NestedWarmStart",
        "license": "CC0-1.0",
        "mode": "dev_only" if dev_only else "held_out",
        "python_version": sys.version.split()[0],
        "numpy_version": np.__version__,
        "elapsed_seconds": elapsed,
        "dev_seed_range": [DEV_SEEDS[0], DEV_SEEDS[-1]],
        "eval_seed_range": [eval_seeds[0], eval_seeds[-1]],
        "search_seeds": list(search_seeds),
        "tuning_trials_per_seed": n_trials,
        "nested_dev_misses": len(nested_misses),
        "contenders": contenders,
        "paired_twoway_bootstrap_95ci_pct": paired_twoway,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run OP-60b nested warm-start 10-seed benchmark.")
    parser.add_argument("--dev-only", action="store_true", help="Run strictly on dev seeds 0..99.")
    parser.add_argument("--out", type=str, required=True, help="Output JSON path.")
    args = parser.parse_args()
    res = run_op60b(dev_only=args.dev_only)
    Path(args.out).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.out} ({res['mode']}, {res['elapsed_seconds']}s, nested_misses={res['nested_dev_misses']})")


if __name__ == "__main__":
    main()
