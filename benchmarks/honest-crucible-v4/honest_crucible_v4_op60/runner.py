"""Honest Crucible v4 (OP-60) runner: static-bias-controlled ablations, multi-seed spread, paired bootstrap CIs, and 3 negative controls (CC0-1.0)."""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Sequence, Tuple

import numpy as np

from .baselines import (
    BIAS_BOUNDS,
    DualEMABiasPolicy,
    DualEMAV3Policy,
    NaiveInstantV3Policy,
    PerChannelEMABiasPolicy,
)
from .bayes_optimal import BayesOptimalV3Policy
from .environment import (
    CrucibleV3Spec,
    EpisodeV3Data,
    generate_episode_v3,
)
from .myconet_v11_bias import MycoNetV11BiasPolicy

DEV_SEEDS: Tuple[int, ...] = tuple(range(0, 100))
HELDOUT_SEEDS: Tuple[int, ...] = tuple(range(1000, 2000))
NEG_CONTROL_SEEDS: Tuple[int, ...] = tuple(range(2000, 2200))
SEARCH_SEEDS: Tuple[int, ...] = (101, 202, 303)
TUNING_TRIALS: int = 240


def stack_episodes(episodes: Sequence[EpisodeV3Data]) -> Tuple[np.ndarray, np.ndarray]:
    """Pack episodes into read-only (N, T, 5) observations and (N, T) hidden states."""
    obs = np.stack([ep.observations for ep in episodes], axis=0)
    hid = np.stack([ep._hidden_states for ep in episodes], axis=0)
    obs.setflags(write=False)
    hid.setflags(write=False)
    return obs, hid


def eval_policy_batch(
    policy: Any,
    obs_batch: np.ndarray,
    hid_batch: np.ndarray,
    spec: CrucibleV3Spec,
) -> np.ndarray:
    """Evaluate a policy on batched episodes, returning per-episode mean utilities."""
    u_joint = spec.utility_matrix_joint()
    if isinstance(policy, MycoNetV11BiasPolicy):
        acts = policy.run_batch(obs_batch, record_telemetry=True)
    elif hasattr(policy, "run_batch"):
        acts = policy.run_batch(obs_batch)
    else:
        n_ep, n_steps, _ = obs_batch.shape
        acts = np.empty((n_ep, n_steps), dtype=np.int64)
        for i in range(n_ep):
            policy.reset()
            for t in range(n_steps):
                acts[i, t] = policy.act(obs_batch[i, t], t)
    return np.mean(u_joint[acts, hid_batch], axis=1)


def paired_bootstrap_ci(
    diff_pct: np.ndarray,
    *,
    n_resamples: int = 2000,
    seed: int = 20261221,
) -> Dict[str, float]:
    """Paired bootstrap 95% CI on episode-level % of Bayes-ceiling differences."""
    rng = np.random.default_rng(seed)
    n = len(diff_pct)
    idx = rng.integers(0, n, size=(n_resamples, n))
    means = diff_pct[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {
        "mean_diff_pct": round(float(np.mean(diff_pct)), 4),
        "ci95_low_pct": round(float(lo), 4),
        "ci95_high_pct": round(float(hi), 4),
        "p_gt_zero": round(float(np.mean(means > 0.0)), 4),
    }


def _extract_biases(pol: Any) -> List[float] | None:
    if isinstance(pol, MycoNetV11BiasPolicy):
        p = pol.params
        return [0.0, round(p.bias_1, 4), round(p.bias_2, 4), round(p.bias_3, 4)]
    if isinstance(pol, PerChannelEMABiasPolicy):
        return [round(float(x), 4) for x in pol.params.biases]
    if isinstance(pol, DualEMABiasPolicy):
        return [round(float(x), 4) for x in pol.biases]
    return None


def _build_contender_factories(
    spec: CrucibleV3Spec,
    dev_obs: np.ndarray,
    dev_hid: np.ndarray,
    n_trials: int,
) -> List[Tuple[str, Callable[[int], Any], bool]]:
    """Return (name, factory(search_seed) -> policy, is_tunable)."""
    return [
        ("Bayes-Optimal-Ceiling", lambda _s: BayesOptimalV3Policy(spec), False),
        ("Naive-Instant-Argmax", lambda _s: NaiveInstantV3Policy(), False),
        (
            "Dual-EMA-Symmetric",
            lambda s: DualEMAV3Policy.fit_on_dev(dev_obs, dev_hid, spec, n_trials=n_trials, search_seed=s),
            True,
        ),
        (
            "Dual-EMA+Bias",
            lambda s: DualEMABiasPolicy.fit_on_dev(dev_obs, dev_hid, spec, n_trials=n_trials, search_seed=s),
            True,
        ),
        (
            "PerChannel-EMA+Bias",
            lambda s: PerChannelEMABiasPolicy.fit_on_dev(
                dev_obs, dev_hid, spec, n_trials=n_trials, search_seed=s
            ),
            True,
        ),
        (
            "MycoNet-Full+Bias",
            lambda s: MycoNetV11BiasPolicy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=True,
                use_ultrastable=True,
                use_spitzenkorper=True,
                use_conductance=True,
                name="MycoNet-Full+Bias",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-SignOnly+Bias",
            lambda s: MycoNetV11BiasPolicy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=False,
                use_priming=True,
                use_ultrastable=True,
                use_spitzenkorper=True,
                use_conductance=True,
                name="MycoNet-SignOnly+Bias",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-NoPriming+Bias",
            lambda s: MycoNetV11BiasPolicy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=False,
                use_ultrastable=True,
                use_spitzenkorper=True,
                use_conductance=True,
                name="MycoNet-NoPriming+Bias",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-NoUltrastable+Bias",
            lambda s: MycoNetV11BiasPolicy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=True,
                use_ultrastable=False,
                use_spitzenkorper=True,
                use_conductance=True,
                name="MycoNet-NoUltrastable+Bias",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-NoSpitzenkorper+Bias",
            lambda s: MycoNetV11BiasPolicy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=True,
                use_ultrastable=True,
                use_spitzenkorper=False,
                use_conductance=True,
                name="MycoNet-NoSpitzenkorper+Bias",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-NoConductance+Bias",
            lambda s: MycoNetV11BiasPolicy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=False,
                use_priming=True,
                use_ultrastable=True,
                use_spitzenkorper=True,
                use_conductance=False,
                name="MycoNet-NoConductance+Bias",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-NoPriming-NoUltra+Bias",
            lambda s: MycoNetV11BiasPolicy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=False,
                use_ultrastable=False,
                use_spitzenkorper=True,
                use_conductance=True,
                name="MycoNet-NoPriming-NoUltra+Bias",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
    ]


def run_benchmark(
    *,
    dev_only: bool = False,
    n_trials: int = TUNING_TRIALS,
    search_seeds: Sequence[int] = SEARCH_SEEDS,
) -> Dict[str, Any]:
    """Run Honest Crucible v4 (OP-60) in dev-only or held-out mode."""
    t0 = time.perf_counter()
    spec = CrucibleV3Spec()
    dev_episodes = [generate_episode_v3(s, spec) for s in DEV_SEEDS]
    dev_obs, dev_hid = stack_episodes(dev_episodes)

    eval_seeds = DEV_SEEDS if dev_only else HELDOUT_SEEDS
    if dev_only:
        eval_obs, eval_hid = dev_obs, dev_hid
    else:
        eval_episodes = [generate_episode_v3(s, spec) for s in eval_seeds]
        eval_obs, eval_hid = stack_episodes(eval_episodes)

    factories = _build_contender_factories(spec, dev_obs, dev_hid, n_trials)

    per_contender_summary: Dict[str, Any] = {}
    per_episode_mean_scores: Dict[str, np.ndarray] = {}
    first_seed_policies: Dict[str, Any] = {}

    bayes_pol = BayesOptimalV3Policy(spec)
    bayes_ep_scores = eval_policy_batch(bayes_pol, eval_obs, eval_hid, spec)
    bayes_mean = float(np.mean(bayes_ep_scores))

    for name, factory, is_tunable in factories:
        if name == "Bayes-Optimal-Ceiling":
            per_episode_mean_scores[name] = bayes_ep_scores
            per_contender_summary[name] = {
                "param_count": 0,
                "dev_updates": 0,
                "mean_utility": round(bayes_mean, 6),
                "pct_of_bayes": 100.0,
                "search_seed_pcts": [100.0],
                "spread_min_pct": 100.0,
                "spread_max_pct": 100.0,
                "spread_sd_pct": 0.0,
            }
            continue

        seeds_to_run = list(search_seeds) if is_tunable else [search_seeds[0]]
        seed_ep_arrays: List[np.ndarray] = []
        seed_pcts: List[float] = []
        seed_biases: List[List[float]] = []
        telemetry_runs: List[Dict[str, Any]] = []

        for idx, s_seed in enumerate(seeds_to_run):
            pol = factory(s_seed)
            if idx == 0:
                first_seed_policies[name] = pol
            ep_scores = eval_policy_batch(pol, eval_obs, eval_hid, spec)
            seed_ep_arrays.append(ep_scores)
            seed_pcts.append(round(100.0 * float(np.mean(ep_scores)) / bayes_mean, 4))
            b_vec = _extract_biases(pol)
            if b_vec is not None:
                seed_biases.append(b_vec)
            if isinstance(pol, MycoNetV11BiasPolicy):
                denom = max(1, pol.total_steps)
                telemetry_runs.append(
                    {
                        "search_seed": s_seed,
                        "swap_count": pol.swap_count,
                        "max_pair_gap_at_swap": round(pol.max_pair_gap_at_swap, 6),
                        "priming_active_rate": round(pol.priming_active_steps / denom, 4),
                        "max_priming_delta": round(pol.max_priming_delta, 6),
                        "ultra_active_rate": round(pol.ultra_active_steps / denom, 4),
                        "max_ultra_delta": round(pol.max_ultra_delta, 6),
                    }
                )

        mean_ep = np.mean(np.stack(seed_ep_arrays, axis=0), axis=0)
        per_episode_mean_scores[name] = mean_ep
        mean_u = float(np.mean(mean_ep))
        entry: Dict[str, Any] = {
            "param_count": int(first_seed_policies[name].param_count),
            "dev_updates": int(first_seed_policies[name].dev_updates),
            "mean_utility": round(mean_u, 6),
            "pct_of_bayes": round(100.0 * mean_u / bayes_mean, 4),
            "search_seed_pcts": seed_pcts,
            "spread_min_pct": round(float(np.min(seed_pcts)), 4),
            "spread_max_pct": round(float(np.max(seed_pcts)), 4),
            "spread_sd_pct": round(float(np.std(seed_pcts, ddof=0)), 4),
        }
        if seed_biases:
            entry["tuned_biases_per_seed"] = seed_biases
        if telemetry_runs:
            entry["telemetry"] = telemetry_runs
        per_contender_summary[name] = entry

    comparisons = [
        ("MycoNet-Full+Bias", "PerChannel-EMA+Bias"),
        ("MycoNet-Full+Bias", "Dual-EMA+Bias"),
        ("MycoNet-Full+Bias", "Dual-EMA-Symmetric"),
        ("Dual-EMA+Bias", "Dual-EMA-Symmetric"),
        ("MycoNet-NoUltrastable+Bias", "PerChannel-EMA+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-NoUltrastable+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-SignOnly+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-NoPriming+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-NoSpitzenkorper+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-NoConductance+Bias"),
        ("MycoNet-Full+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
    ]
    paired_cis: Dict[str, Dict[str, float]] = {}
    for a, b in comparisons:
        diff_pct = 100.0 * (per_episode_mean_scores[a] - per_episode_mean_scores[b]) / bayes_mean
        paired_cis[f"{a} - {b}"] = paired_bootstrap_ci(diff_pct)

    neg_controls: Dict[str, Any] = {}
    full_pol = first_seed_policies["MycoNet-Full+Bias"]
    sign_pol = first_seed_policies["MycoNet-SignOnly+Bias"]
    perch_pol = first_seed_policies["PerChannel-EMA+Bias"]

    # NC-1: Zero-Signal Pure Noise
    spec_nc1 = CrucibleV3Spec(zero_signal_control=True)
    obs_nc1, hid_nc1 = stack_episodes([generate_episode_v3(s, spec_nc1) for s in NEG_CONTROL_SEEDS])
    b_nc1 = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec_nc1), obs_nc1, hid_nc1, spec_nc1)))
    f_nc1 = float(np.mean(eval_policy_batch(full_pol, obs_nc1, hid_nc1, spec_nc1)))
    p_nc1 = float(np.mean(eval_policy_batch(perch_pol, obs_nc1, hid_nc1, spec_nc1)))
    neg_controls["NC1_zero_signal"] = {
        "bayes_utility": round(b_nc1, 6),
        "myconet_full_bias_utility": round(f_nc1, 6),
        "perchannel_ema_bias_utility": round(p_nc1, 6),
        "myconet_minus_bayes": round(f_nc1 - b_nc1, 6),
    }

    # NC-2: Fixed Polarity (p_stay_meta = 1.0)
    # Compare both retuned SignOnly+Bias AND same-weights swap-disabled toggle.
    spec_nc2 = CrucibleV3Spec(p_stay_meta=1.0)
    obs_nc2, hid_nc2 = stack_episodes([generate_episode_v3(s, spec_nc2) for s in NEG_CONTROL_SEEDS])
    b_nc2 = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec_nc2), obs_nc2, hid_nc2, spec_nc2)))
    f_nc2 = eval_policy_batch(full_pol, obs_nc2, hid_nc2, spec_nc2)
    nc2_swaps = int(full_pol.swap_count)
    s_nc2 = eval_policy_batch(sign_pol, obs_nc2, hid_nc2, spec_nc2)
    same_weights_noswap = MycoNetV11BiasPolicy(
        params=full_pol.params,
        spec=spec_nc2,
        use_polarity_track=True,
        use_conductance_swap=False,
        use_priming=True,
        use_ultrastable=True,
        use_spitzenkorper=True,
        use_conductance=True,
        name="NC2-SameWeights-NoSwap",
    )
    sw_nc2 = eval_policy_batch(same_weights_noswap, obs_nc2, hid_nc2, spec_nc2)
    neg_controls["NC2_fixed_polarity"] = {
        "bayes_utility": round(b_nc2, 6),
        "myconet_full_bias_pct": round(100.0 * float(np.mean(f_nc2)) / b_nc2, 4),
        "myconet_signonly_bias_pct": round(100.0 * float(np.mean(s_nc2)) / b_nc2, 4),
        "same_weights_noswap_pct": round(100.0 * float(np.mean(sw_nc2)) / b_nc2, 4),
        "full_minus_signonly_pct": round(100.0 * float(np.mean(f_nc2 - s_nc2)) / b_nc2, 4),
        "full_minus_same_weights_noswap_pct": round(100.0 * float(np.mean(f_nc2 - sw_nc2)) / b_nc2, 4),
        "swap_count_on_fixed_polarity": nc2_swaps,
    }

    # NC-3: Symmetric Sub-Regime Control (RETUNED on symmetric dev 0..99 across all search seeds)
    spec_nc3 = CrucibleV3Spec(symmetric_sub_control=True)
    dev_obs_nc3, dev_hid_nc3 = stack_episodes([generate_episode_v3(s, spec_nc3) for s in DEV_SEEDS])
    obs_nc3, hid_nc3 = stack_episodes([generate_episode_v3(s, spec_nc3) for s in NEG_CONTROL_SEEDS])
    b_nc3 = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec_nc3), obs_nc3, hid_nc3, spec_nc3)))
    nc3_full_runs = []
    nc3_nou_runs = []
    for s_seed in search_seeds:
        p_full = MycoNetV11BiasPolicy.fit_variant_on_dev(
            dev_obs_nc3, dev_hid_nc3, spec_nc3,
            use_ultrastable=True, name="NC3-Full+Bias", n_trials=n_trials, search_seed=s_seed
        )
        p_nou = MycoNetV11BiasPolicy.fit_variant_on_dev(
            dev_obs_nc3, dev_hid_nc3, spec_nc3,
            use_ultrastable=False, name="NC3-NoUltra+Bias", n_trials=n_trials, search_seed=s_seed
        )
        nc3_full_runs.append(eval_policy_batch(p_full, obs_nc3, hid_nc3, spec_nc3))
        nc3_nou_runs.append(eval_policy_batch(p_nou, obs_nc3, hid_nc3, spec_nc3))
    f_nc3 = np.mean(np.stack(nc3_full_runs, axis=0), axis=0)
    nu_nc3 = np.mean(np.stack(nc3_nou_runs, axis=0), axis=0)
    nc3_ci = paired_bootstrap_ci(100.0 * (f_nc3 - nu_nc3) / b_nc3)
    neg_controls["NC3_symmetric_sub_regime_retuned"] = {
        "bayes_utility": round(b_nc3, 6),
        "myconet_full_bias_pct": round(100.0 * float(np.mean(f_nc3)) / b_nc3, 4),
        "myconet_no_ultrastable_bias_pct": round(100.0 * float(np.mean(nu_nc3)) / b_nc3, 4),
        "full_minus_no_ultrastable_ci95_pct": nc3_ci,
    }

    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "benchmark": "Honest-Crucible-v4-OP60",
        "license": "CC0-1.0",
        "mode": "dev_only" if dev_only else "held_out",
        "python_version": sys.version.split()[0],
        "numpy_version": np.__version__,
        "elapsed_seconds": elapsed,
        "spec": dataclasses.asdict(spec),
        "bias_bounds": [list(b) for b in BIAS_BOUNDS],
        "dev_seed_range": [DEV_SEEDS[0], DEV_SEEDS[-1]],
        "eval_seed_range": [eval_seeds[0], eval_seeds[-1]],
        "neg_control_seed_range": [NEG_CONTROL_SEEDS[0], NEG_CONTROL_SEEDS[-1]],
        "search_seeds": list(search_seeds),
        "tuning_trials_per_seed": n_trials,
        "contenders": per_contender_summary,
        "paired_bootstrap_95ci_pct": paired_cis,
        "negative_controls": neg_controls,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Honest Crucible v4 (OP-60).")
    parser.add_argument("--dev-only", action="store_true", help="Run strictly on dev seeds 0..99.")
    parser.add_argument("--out", type=str, required=True, help="Output JSON path.")
    args = parser.parse_args()
    res = run_benchmark(dev_only=args.dev_only)
    out_path = Path(args.out)
    out_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({res['mode']}, {res['elapsed_seconds']}s)")


if __name__ == "__main__":
    main()
