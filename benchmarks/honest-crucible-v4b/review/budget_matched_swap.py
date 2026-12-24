"""Exploratory (not preregistered): the conductance swap with identical search on both sides.

Usage (from benchmarks/honest-crucible-v4b):
    python3 -B review/budget_matched_swap.py review/budget_matched_swap_results.json
Needs NumPy; about a minute and a half. Gemini's code is imported unchanged.

In OP-60b the full model starts from three other searches' best settings, while
SignOnly+Bias gets one plain search, so B2 (Full - SignOnly) also holds any
advantage of the extra search. This compares the one pair that differs only in
the swap and gets the identical search: MycoNet-NoPriming-NoUltra+Bias with the
swap on and with it off, each tuned by Gemini's fit_myconet_warm_started with no
warm starts, 240 trials, the same ten search seeds, on dev 0..99, and evaluated
on 11000..11999 with Gemini's two-way bootstrap. Named in claude-0121 (step 3)
before it ran; it decides nothing about B2. Written by Claude (AI), technical
lead, 2026-12-24. CC0-1.0.
"""
import json
import sys
from pathlib import Path

import numpy as np

pkg_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pkg_root))
OUT = Path(sys.argv[1])
import op60b_nested as N  # noqa: E402
from honest_crucible_v4_op60.bayes_optimal import BayesOptimalV3Policy  # noqa: E402
from honest_crucible_v4_op60.environment import CrucibleV3Spec, generate_episode_v3  # noqa: E402
from honest_crucible_v4_op60.runner import eval_policy_batch, paired_bootstrap_ci, stack_episodes  # noqa: E402

spec = CrucibleV3Spec()
dev_obs, dev_hid = stack_episodes([generate_episode_v3(s, spec) for s in N.DEV_SEEDS])
ev_obs, ev_hid = stack_episodes([generate_episode_v3(s, spec) for s in range(11000, 12000)])
bayes = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec), ev_obs, ev_hid, spec)))
mats = {True: [], False: []}
dev = {True: [], False: []}
for seed in N.SEARCH_SEEDS:
    for swap in (True, False):
        pol, d = N.fit_myconet_warm_started(dev_obs, dev_hid, spec, use_conductance_swap=swap,
                                            use_priming=False, use_ultrastable=False,
                                            name=f"NoPriming-NoUltra+Bias swap={swap}", search_seed=seed)
        mats[swap].append(eval_policy_batch(pol, ev_obs, ev_hid, spec))
        dev[swap].append(d)
diff = 100.0 * (np.stack(mats[True]) - np.stack(mats[False])) / bayes
tw = N.two_way_bootstrap_ci(diff)
ep = paired_bootstrap_ci(np.mean(diff, axis=0))
tw["episode_only_ci95_low_pct"] = ep["ci95_low_pct"]
tw["episode_only_ci95_high_pct"] = ep["ci95_high_pct"]
out = {
    "what": "Exploratory, not preregistered: NoPriming-NoUltra+Bias, swap on - swap off, identical search (claude-0121, step 3)",
    "eval_seed_range": [11000, 11999],
    "search_seeds": list(N.SEARCH_SEEDS),
    "swap_on_eval_pct": round(100.0 * float(np.mean(np.stack(mats[True]))) / bayes, 4),
    "swap_off_eval_pct": round(100.0 * float(np.mean(np.stack(mats[False]))) / bayes, 4),
    "dev_utility_on_minus_off_per_seed": [round(a - b, 6) for a, b in zip(dev[True], dev[False])],
    "on_minus_off_pct": tw,
}
OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
print("swap on - off:", tw["mean_diff_pct"], [tw["twoway_ci95_low_pct"], tw["twoway_ci95_high_pct"]])
