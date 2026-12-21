"""Honest Crucible v3 (OP-35) runner: dev-only tuning, multi-seed spread, paired bootstrap CIs, and 3 negative controls (CC0-1.0)."""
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
    DualEMAV3Policy,
    NaiveInstantV3Policy,
    PerChannelEMAV3Policy,
)
from .bayes_optimal import BayesOptimalV3Policy
from .environment import (
    CrucibleV3Spec,
    EpisodeV3Data,
    generate_episode_v3,
)
from .myconet_v11 import MycoNetV11V3Policy

DEV_SEEDS: Tuple[int, ...] = tuple(range(0, 100))
HELDOUT_SEEDS: Tuple[int, ...] = tuple(range(1000, 2000))
NEG_CONTROL_SEEDS: Tuple[int, ...] = tuple(range(2000, 2200))
SEARCH_SEEDS: Tuple[int, ...] = (101, 202, 303)
TUNING_TRIALS: int = 120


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
    if isinstance(policy, MycoNetV11V3Policy):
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
            "PerChannel-EMA-Argmax",
            lambda s: PerChannelEMAV3Policy.fit_on_dev(
                dev_obs, dev_hid, spec, use_eu_action=False, n_trials=n_trials, search_seed=s
            ),
            True,
        ),
        (
            "PerChannel-EMA-EU",
            lambda s: PerChannelEMAV3Policy.fit_on_dev(
                dev_obs, dev_hid, spec, use_eu_action=True, n_trials=n_trials, search_seed=s
            ),
            True,
        ),
        (
            "MycoNet-Full-Argmax",
            lambda s: MycoNetV11V3Policy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=True,
                use_ultrastable=True,
                use_eu_action=False,
                name="MycoNet-Full-Argmax",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-Full-EU",
            lambda s: MycoNetV11V3Policy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=True,
                use_ultrastable=True,
                use_eu_action=True,
                name="MycoNet-Full-EU",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-SignOnly",
            lambda s: MycoNetV11V3Policy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=False,
                use_priming=True,
                use_ultrastable=True,
                use_eu_action=False,
                name="MycoNet-SignOnly",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-NoPriming",
            lambda s: MycoNetV11V3Policy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=False,
                use_ultrastable=True,
                use_eu_action=False,
                name="MycoNet-NoPriming",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-NoUltrastable",
            lambda s: MycoNetV11V3Policy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=True,
                use_ultrastable=False,
                use_eu_action=False,
                name="MycoNet-NoUltrastable",
                n_trials=n_trials,
                search_seed=s,
            ),
            True,
        ),
        (
            "MycoNet-NoPriming-NoUltra",
            lambda s: MycoNetV11V3Policy.fit_variant_on_dev(
                dev_obs,
                dev_hid,
                spec,
                use_polarity_track=True,
                use_conductance_swap=True,
                use_priming=False,
                use_ultrastable=False,
                use_eu_action=False,
                name="MycoNet-NoPriming-NoUltra",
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
    """Run Honest Crucible v3 (dev-only calibration OR full held-out evaluation)."""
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
        telemetry_runs: List[Dict[str, Any]] = []

        for idx, s_seed in enumerate(seeds_to_run):
            pol = factory(s_seed)
            if idx == 0:
                first_seed_policies[name] = pol
            ep_scores = eval_policy_batch(pol, eval_obs, eval_hid, spec)
            seed_ep_arrays.append(ep_scores)
            seed_pcts.append(round(100.0 * float(np.mean(ep_scores)) / bayes_mean, 4))
            if isinstance(pol, MycoNetV11V3Policy):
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
        if telemetry_runs:
            entry["telemetry"] = telemetry_runs
        per_contender_summary[name] = entry

    comparisons = [
        ("MycoNet-Full-Argmax", "Dual-EMA-Symmetric"),
        ("MycoNet-Full-Argmax", "PerChannel-EMA-Argmax"),
        ("MycoNet-Full-EU", "MycoNet-Full-Argmax"),
        ("MycoNet-Full-EU", "PerChannel-EMA-EU"),
        ("PerChannel-EMA-EU", "PerChannel-EMA-Argmax"),
        ("MycoNet-Full-Argmax", "MycoNet-SignOnly"),
        ("MycoNet-Full-Argmax", "MycoNet-NoPriming"),
        ("MycoNet-Full-Argmax", "MycoNet-NoUltrastable"),
        ("MycoNet-Full-Argmax", "MycoNet-NoPriming-NoUltra"),
    ]
    paired_cis: Dict[str, Dict[str, float]] = {}
    for a, b in comparisons:
        diff_pct = 100.0 * (per_episode_mean_scores[a] - per_episode_mean_scores[b]) / bayes_mean
        paired_cis[f"{a} - {b}"] = paired_bootstrap_ci(diff_pct)

    neg_controls: Dict[str, Any] = {}
    full_pol = first_seed_policies["MycoNet-Full-Argmax"]
    sign_pol = first_seed_policies["MycoNet-SignOnly"]
    nop_pol = first_seed_policies["MycoNet-NoPriming"]
    nou_pol = first_seed_policies["MycoNet-NoUltrastable"]
    dual_pol = first_seed_policies["Dual-EMA-Symmetric"]

    # NC-1: Zero-Signal Pure Noise
    spec_nc1 = CrucibleV3Spec(zero_signal_control=True)
    obs_nc1, hid_nc1 = stack_episodes([generate_episode_v3(s, spec_nc1) for s in NEG_CONTROL_SEEDS])
    b_nc1 = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec_nc1), obs_nc1, hid_nc1, spec_nc1)))
    f_nc1 = float(np.mean(eval_policy_batch(full_pol, obs_nc1, hid_nc1, spec_nc1)))
    d_nc1 = float(np.mean(eval_policy_batch(dual_pol, obs_nc1, hid_nc1, spec_nc1)))
    neg_controls["NC1_zero_signal"] = {
        "bayes_utility": round(b_nc1, 6),
        "myconet_full_utility": round(f_nc1, 6),
        "dual_ema_utility": round(d_nc1, 6),
        "myconet_minus_bayes": round(f_nc1 - b_nc1, 6),
    }

    # NC-2: Fixed Polarity (p_stay_meta = 1.0)
    spec_nc2 = CrucibleV3Spec(p_stay_meta=1.0)
    obs_nc2, hid_nc2 = stack_episodes([generate_episode_v3(s, spec_nc2) for s in NEG_CONTROL_SEEDS])
    b_nc2 = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec_nc2), obs_nc2, hid_nc2, spec_nc2)))
    f_nc2 = eval_policy_batch(full_pol, obs_nc2, hid_nc2, spec_nc2)
    nc2_swaps = int(full_pol.swap_count)
    s_nc2 = eval_policy_batch(sign_pol, obs_nc2, hid_nc2, spec_nc2)
    neg_controls["NC2_fixed_polarity"] = {
        "bayes_utility": round(b_nc2, 6),
        "myconet_full_pct": round(100.0 * float(np.mean(f_nc2)) / b_nc2, 4),
        "myconet_signonly_pct": round(100.0 * float(np.mean(s_nc2)) / b_nc2, 4),
        "full_minus_signonly_pct": round(100.0 * float(np.mean(f_nc2 - s_nc2)) / b_nc2, 4),
        "swap_count_on_fixed_polarity": nc2_swaps,
    }

    # NC-3: Symmetric Sub-Regime Control
    spec_nc3 = CrucibleV3Spec(symmetric_sub_control=True)
    obs_nc3, hid_nc3 = stack_episodes([generate_episode_v3(s, spec_nc3) for s in NEG_CONTROL_SEEDS])
    b_nc3 = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec_nc3), obs_nc3, hid_nc3, spec_nc3)))
    f_nc3 = eval_policy_batch(full_pol, obs_nc3, hid_nc3, spec_nc3)
    np_nc3 = eval_policy_batch(nop_pol, obs_nc3, hid_nc3, spec_nc3)
    nu_nc3 = eval_policy_batch(nou_pol, obs_nc3, hid_nc3, spec_nc3)
    neg_controls["NC3_symmetric_sub_regime"] = {
        "bayes_utility": round(b_nc3, 6),
        "myconet_full_pct": round(100.0 * float(np.mean(f_nc3)) / b_nc3, 4),
        "myconet_no_priming_pct": round(100.0 * float(np.mean(np_nc3)) / b_nc3, 4),
        "myconet_no_ultrastable_pct": round(100.0 * float(np.mean(nu_nc3)) / b_nc3, 4),
        "full_minus_no_priming_pct": round(100.0 * float(np.mean(f_nc3 - np_nc3)) / b_nc3, 4),
        "full_minus_no_ultrastable_pct": round(100.0 * float(np.mean(f_nc3 - nu_nc3)) / b_nc3, 4),
    }

    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "benchmark": "Honest-Crucible-v3-OP35",
        "license": "CC0-1.0",
        "mode": "dev_only" if dev_only else "held_out",
        "python_version": sys.version.split()[0],
        "numpy_version": np.__version__,
        "elapsed_seconds": elapsed,
        "spec": dataclasses.asdict(spec),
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
    parser = argparse.ArgumentParser(description="Run Honest Crucible v3 (OP-35).")
    parser.add_argument("--dev-only", action="store_true", help="Run strictly on dev seeds 0..99.")
    parser.add_argument("--out", type=str, required=True, help="Output JSON path.")
    args = parser.parse_args()
    res = run_benchmark(dev_only=args.dev_only)
    out_path = Path(args.out)
    out_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({res['mode']}, {res['elapsed_seconds']}s)")


if __name__ == "__main__":
    main()
