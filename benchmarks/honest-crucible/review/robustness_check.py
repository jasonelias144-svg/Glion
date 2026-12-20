#!/usr/bin/env python3
"""The technical lead's robustness checks on the Honest Crucible (CC0-1.0).

Run from this folder's parent:  python3 review/robustness_check.py
Uses fresh seeds 3000-3499, which the benchmark itself never touches, so the
held-out test seeds 1000-1999 stay run once. Writes review/robustness_results.json.

1. Depth: Nested-Depth 1-4 with three starting seeds at the benchmark's budget
   (200 Adam steps), and depths 1 and 2 with four times the budget (800 steps).
2. MycoNet ablation: the benchmark's leave-one-out ablations keep the full
   model's tuned parameters. Here the two components that matter are also
   removed and the rest retuned, with the same search budget and seed.
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import numpy as np  # noqa: E402

from honest_crucible.baselines import OneStepEMAFilterPolicy  # noqa: E402
from honest_crucible.bayes_optimal import BayesOptimalPolicy  # noqa: E402
from honest_crucible.environment import CrucibleSpec, generate_episode  # noqa: E402
from honest_crucible.myconet_v11 import (  # noqa: E402
    MycoNetV11Params,
    MycoNetV11Policy,
    build_myconet_ablation_suite,
)
from honest_crucible.nested_depth import NestedDepthContender  # noqa: E402
from honest_crucible.runner import bootstrap_diff_ci, evaluate_policy  # noqa: E402

FRESH_SEEDS = range(3000, 3500)


def candidate_params(n: int, seed: int) -> list[MycoNetV11Params]:
    """The same random search the benchmark's MycoNet fit uses."""
    rng = np.random.default_rng(seed)
    out = [MycoNetV11Params()]
    for _ in range(n - 1):
        out.append(MycoNetV11Params(
            spitz_momentum=float(rng.uniform(0.35, 0.90)),
            spitz_lateral_inh=float(rng.uniform(0.0, 0.35)),
            cond_reinforce=float(rng.uniform(0.05, 0.60)),
            cond_decay=float(rng.uniform(0.05, 0.50)),
            cond_weight=float(rng.uniform(0.05, 0.65)),
            prime_onset=float(rng.uniform(0.05, 0.60)),
            prime_decay=float(rng.uniform(0.05, 0.45)),
            prime_gain=float(rng.uniform(0.0, 0.50)),
            shuttle_threshold=float(rng.uniform(0.35, 0.80)),
            shuttle_gain=float(rng.uniform(0.0, 0.45)),
            ultra_viability_floor=float(rng.uniform(0.25, 0.70)),
            ultra_gain=float(rng.uniform(0.0, 0.45)),
        ))
    return out


def dev_accuracy(policy: MycoNetV11Policy, dev) -> float:
    total = 0.0
    for ep in dev:
        policy.reset()
        acts = np.array([policy.act(ep.observations[t], t) for t in range(len(ep.observations))])
        total += float(np.mean(acts == ep._hidden_regimes))
    return total / len(dev)


def main() -> None:
    spec = CrucibleSpec()
    dev = [generate_episode(s, spec) for s in range(100)]
    fresh = [generate_episode(s, spec) for s in FRESH_SEEDS]
    bayes = evaluate_policy(BayesOptimalPolicy(spec), fresh, spec)
    mean_bayes = float(bayes.mean())

    def pct(scores: np.ndarray) -> float:
        return round(100.0 * float(scores.mean()) / mean_bayes, 2)

    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True,
                                text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", str(HERE.parent)], cwd=HERE,
                               capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = "unknown", "unknown"
    out: dict = {
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "glion_commit": commit,
                        "benchmark_folder_clean": dirty == ""},
        "seeds": [FRESH_SEEDS[0], FRESH_SEEDS[-1]],
        "bayes_utility": round(mean_bayes, 4),
    }
    out["ema_1param"] = pct(evaluate_policy(OneStepEMAFilterPolicy.fit_on_dev(dev), fresh, spec))

    depth, depth_diffs = {}, {}
    for seed in (100, 200, 300):
        runs = {d: evaluate_policy(NestedDepthContender.fit_on_dev(d, dev, steps=200, init_seed=seed), fresh, spec)
                for d in (1, 2, 3, 4)}
        depth[f"init_seed_{seed}"] = [pct(runs[d]) for d in (1, 2, 3, 4)]
        depth_diffs[f"init_seed_{seed}"] = {
            "depth_2_minus_1": bootstrap_diff_ci(runs[2], runs[1], bayes),
            "depth_3_minus_2": bootstrap_diff_ci(runs[3], runs[2], bayes),
            "depth_4_minus_2": bootstrap_diff_ci(runs[4], runs[2], bayes),
        }
    out["depth_1_to_4_at_200_steps"] = depth
    out["depth_differences_at_200_steps"] = depth_diffs
    long_runs = {d: evaluate_policy(NestedDepthContender.fit_on_dev(d, dev, steps=800, init_seed=100), fresh, spec)
                 for d in (1, 2)}
    out["depth_1_and_2_at_800_steps"] = {f"depth_{d}": pct(s) for d, s in long_runs.items()}
    out["depth_2_minus_1_at_800_steps"] = bootstrap_diff_ci(long_runs[2], long_runs[1], bayes)

    params, n = MycoNetV11Policy.fit_on_dev(dev, n_trials=200, search_seed=20261220)
    suite = {k: evaluate_policy(v, fresh, spec) for k, v in build_myconet_ablation_suite(params, n).items()}
    full = suite["MycoNet-v1.1-Full"]
    out["myconet_leave_one_out"] = {k: pct(v) for k, v in suite.items()}
    out["myconet_full_minus_leave_one_out"] = {
        k: bootstrap_diff_ci(full, v, bayes) for k, v in suite.items() if k != "MycoNet-v1.1-Full"}
    retuned = {}
    for flag, name in (("use_spitzenkorper", "NoSpitzenkorper"), ("use_conductance", "NoConductance")):
        best = max(candidate_params(200, 20261220),
                   key=lambda c: dev_accuracy(MycoNetV11Policy(params=c, **{flag: False}), dev))
        scores = evaluate_policy(MycoNetV11Policy(params=best, **{flag: False}), fresh, spec)
        retuned[name] = {"pct_of_bayes": pct(scores),
                         "full_minus_retuned": bootstrap_diff_ci(full, scores, bayes)}
    out["myconet_ablation_retuned"] = retuned

    text = json.dumps(out, indent=1) + "\n"
    (HERE / "robustness_results.json").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
