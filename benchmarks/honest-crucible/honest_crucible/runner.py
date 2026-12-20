"""Evaluation runner, bootstrap statistics, and leakage/negative-control audits (CC0-1.0)."""
from __future__ import annotations

import ast
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

from .baselines import (
    LogisticWindowPolicy,
    OneStepEMAFilterPolicy,
    RandomPolicy,
    SingleStepArgmaxPolicy,
)
from .bayes_optimal import BayesOptimalPolicy
from .environment import CrucibleSpec, EpisodeData, generate_episode, score_actions
from .myconet_v11 import MycoNetV11Policy, build_myconet_ablation_suite
from .nested_depth import NestedDepthContender


def rollout_policy(policy: Any, episode: EpisodeData) -> np.ndarray:
    """Run a policy on an episode, exposing ONLY noisy observations and step index."""
    if isinstance(policy, RandomPolicy):
        policy.reset(episode_seed=episode.seed)
    else:
        policy.reset()
    obs = episode.observations
    T = obs.shape[0]
    actions = np.empty(T, dtype=np.int64)
    for t in range(T):
        actions[t] = int(policy.act(obs[t], t))
    return actions


def evaluate_policy(
    policy: Any,
    episodes: Sequence[EpisodeData],
    spec: CrucibleSpec,
) -> np.ndarray:
    """Return per-episode mean utilities of shape (len(episodes),)."""
    scores = np.empty(len(episodes), dtype=np.float64)
    for idx, ep in enumerate(episodes):
        acts = rollout_policy(policy, ep)
        scores[idx] = score_actions(acts, ep, spec)
    return scores


def bootstrap_fraction_ci(
    scores: np.ndarray,
    bayes_scores: np.ndarray,
    n_boot: int = 2000,
    boot_seed: int = 2026,
) -> Dict[str, float]:
    """Compute mean and paired 95% bootstrap CI of fraction of Bayes ceiling."""
    rng = np.random.default_rng(boot_seed)
    n = len(scores)
    mean_raw = float(np.mean(scores))
    mean_bayes = float(np.mean(bayes_scores))
    frac = mean_raw / mean_bayes

    idx = rng.integers(0, n, size=(n_boot, n))
    boot_raw = np.mean(scores[idx], axis=1)
    boot_bayes = np.mean(bayes_scores[idx], axis=1)
    boot_frac = boot_raw / boot_bayes

    lo, hi = np.percentile(boot_frac, [2.5, 97.5])
    raw_lo, raw_hi = np.percentile(boot_raw, [2.5, 97.5])
    return {
        "mean_utility": round(mean_raw, 6),
        "utility_ci95_low": round(float(raw_lo), 6),
        "utility_ci95_high": round(float(raw_hi), 6),
        "frac_of_bayes": round(float(frac), 6),
        "frac_ci95_low": round(float(lo), 6),
        "frac_ci95_high": round(float(hi), 6),
    }


def bootstrap_diff_ci(
    scores_a: np.ndarray,
    scores_b: np.ndarray,
    bayes_scores: np.ndarray,
    n_boot: int = 2000,
    boot_seed: int = 2027,
) -> Dict[str, float | bool]:
    """Paired bootstrap 95% CI for (A - B) expressed as fraction of Bayes ceiling."""
    rng = np.random.default_rng(boot_seed)
    n = len(scores_a)
    mean_bayes = float(np.mean(bayes_scores))
    diff_frac = float(np.mean(scores_a - scores_b)) / mean_bayes

    idx = rng.integers(0, n, size=(n_boot, n))
    boot_diff = np.mean(scores_a[idx] - scores_b[idx], axis=1) / np.mean(bayes_scores[idx], axis=1)
    lo, hi = np.percentile(boot_diff, [2.5, 97.5])
    distinguishable = bool((lo > 0.0) or (hi < 0.0))
    return {
        "delta_frac_of_bayes": round(diff_frac, 6),
        "delta_ci95_low": round(float(lo), 6),
        "delta_ci95_high": round(float(hi), 6),
        "distinguishable_at_95": distinguishable,
    }


def run_static_act_leakage_audit(package_dir: Path) -> Dict[str, Any]:
    """AST audit confirming no contender act() method references hidden regime names."""
    forbidden = {"_hidden_regimes", "hidden_regimes", "true_regime", "regimes"}
    files_checked = ["bayes_optimal.py", "baselines.py", "nested_depth.py", "myconet_v11.py"]
    violations: List[str] = []

    for fname in files_checked:
        src = (package_dir / fname).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=fname)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "act":
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Name) and sub.id in forbidden:
                        violations.append(f"{fname}:act references Name '{sub.id}'")
                    elif isinstance(sub, ast.Attribute) and sub.attr in forbidden:
                        violations.append(f"{fname}:act references Attr '{sub.attr}'")
    return {
        "files_checked": files_checked,
        "violations": violations,
        "passed": len(violations) == 0,
    }


def check_regime_swap_invariance(
    policy: Any,
    episode: EpisodeData,
) -> bool:
    """Verify policy outputs identical actions when hidden regimes change but obs do not."""
    swapped_regimes = ((episode._hidden_regimes + 1) % 4).copy()
    swapped_regimes.setflags(write=False)
    ep_swapped = EpisodeData(
        seed=episode.seed,
        observations=episode.observations,
        _hidden_regimes=swapped_regimes,
    )
    acts_orig = rollout_policy(policy, episode)
    acts_swap = rollout_policy(policy, ep_swapped)
    return bool(np.array_equal(acts_orig, acts_swap))


def run_negative_control_checks(spec: CrucibleSpec) -> Dict[str, bool]:
    """Verify checks CAN fail (standards/evidence.md Rule 2).

    1. A deliberately leaking contender must FAIL regime-swap invariance.
    2. A known ground-truth scorer test must pass exact values and catch an off-by-one bug.
    """
    ep = generate_episode(seed=0, spec=spec)

    # 1. Deliberately leaking dummy contender that peeks at hidden_regimes
    class _LeakyDummy:
        def __init__(self, ep_ref: EpisodeData) -> None:
            self._ep = ep_ref

        def reset(self) -> None:
            pass

        def act(self, obs: np.ndarray, step: int) -> int:
            return int(self._ep._hidden_regimes[step])

    swapped_regimes = ((ep._hidden_regimes + 1) % 4).copy()
    swapped_regimes.setflags(write=False)
    ep_swap = EpisodeData(seed=ep.seed, observations=ep.observations, _hidden_regimes=swapped_regimes)
    acts_a = rollout_policy(_LeakyDummy(ep), ep)
    acts_b = rollout_policy(_LeakyDummy(ep_swap), ep_swap)
    leak_caught = not bool(np.array_equal(acts_a, acts_b))

    # 2. Scorer unit check on known ground truth + deliberate off-by-one failure check
    exact_1 = score_actions(ep._hidden_regimes, ep, spec)
    exact_0 = score_actions((ep._hidden_regimes + 1) % 4, ep, spec)
    half_acts = ep._hidden_regimes.copy()
    half_acts[len(half_acts) // 2 :] = (half_acts[len(half_acts) // 2 :] + 1) % 4
    exact_half = score_actions(half_acts, ep, spec)
    scorer_exact_ok = (
        abs(exact_1 - 1.0) < 1e-12
        and abs(exact_0 - 0.0) < 1e-12
        and abs(exact_half - 0.5) < 1e-12
    )
    # Off-by-one shifted actions must NOT score 1.0 on a non-constant regime trajectory
    shifted = np.roll(ep._hidden_regimes, 1)
    shifted_caught = score_actions(shifted, ep, spec) < 1.0

    return {
        "leaky_contender_caught": leak_caught,
        "scorer_exact_ground_truth_ok": scorer_exact_ok,
        "scorer_off_by_one_caught": shifted_caught,
    }


def fit_all_contenders_on_dev(
    dev_episodes: Sequence[EpisodeData],
    spec: CrucibleSpec,
) -> Tuple[List[Any], Dict[str, Any]]:
    """Train/tune all contenders strictly on dev episodes (0..99)."""
    bayes = BayesOptimalPolicy(spec=spec)
    rand = RandomPolicy(n_actions=spec.n_actions, policy_seed=0)
    argmax1 = SingleStepArgmaxPolicy()
    ema1 = OneStepEMAFilterPolicy.fit_on_dev(dev_episodes)
    logistic = LogisticWindowPolicy.fit_on_dev(
        dev_episodes, ema_alpha=ema1.alpha, steps=200, lr=0.08, l2=1e-3
    )

    nested = [
        NestedDepthContender.fit_on_dev(
            depth=d, dev_episodes=dev_episodes, steps=200, lr=0.03, l2=1e-4, init_seed=100
        )
        for d in (1, 2, 3, 4)
    ]

    myco_params, myco_updates = MycoNetV11Policy.fit_on_dev(
        dev_episodes, n_trials=200, search_seed=20261220
    )
    myco_suite = build_myconet_ablation_suite(myco_params, dev_updates=myco_updates)

    contenders: List[Any] = [
        bayes,
        rand,
        argmax1,
        ema1,
        logistic,
        *nested,
        *myco_suite.values(),
    ]
    fit_meta = {
        "ema_alpha_dev": round(ema1.alpha, 4),
        "myconet_params_dev": {
            k: round(float(v), 4) for k, v in myco_params.__dict__.items()
        },
    }
    return contenders, fit_meta
