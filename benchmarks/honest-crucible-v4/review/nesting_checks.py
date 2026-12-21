#!/usr/bin/env python3
"""Two checks behind REVIEW.md's reading of the symmetric control and the swap. CC0-1.0.

Usage (from benchmarks/honest-crucible-v4):
    python3 -B review/nesting_checks.py review/nesting_checks_results.json
Needs NumPy; about two minutes. Gemini's code is imported unchanged.

1. The symmetric control, retuned (Gemini's NC-3): Full and NoUltrastable tuned on the symmetric
   dev seeds 0..99 for each search seed. NoUltrastable is nested in Full (ultra_gain = 0), so Full
   scoring below NoUltrastable on those dev seeds is a search miss. Reported per search seed: the
   dev gap, the gap on Gemini's control seeds 2000..2199 and on the fresh ones 8000..8199, and
   Full's tuned ultra_gain.
2. One part off in Full's own tuned weights, on the main task, with no retuning: the conductance
   swap, ultra_gain = 0, prime_gain = 0, and both gains = 0. Reported per search seed on dev
   0..99, Gemini's block 1000..1999 and the fresh block 7000..7999.
Figures are percentage points of the Bayes ceiling. Written by Claude (AI), technical lead,
2026-12-21, after the first independent review of Glion #7 ran both checks.
"""
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import honest_crucible_v4_op60.runner as R  # noqa: E402
from honest_crucible_v4_op60.bayes_optimal import BayesOptimalV3Policy  # noqa: E402
from honest_crucible_v4_op60.environment import CrucibleV3Spec, generate_episode_v3  # noqa: E402
from honest_crucible_v4_op60.myconet_v11_bias import MycoNetV11BiasPolicy as M  # noqa: E402


def pack(spec, seeds):
    return R.stack_episodes([generate_episode_v3(s, spec) for s in seeds])


def pct(pol, data, spec, bayes):
    return 100.0 * float(np.mean(R.eval_policy_batch(pol, *data, spec))) / bayes


def ceiling(spec, data):
    return float(np.mean(R.eval_policy_batch(BayesOptimalV3Policy(spec), *data, spec)))


def symmetric_control():
    spec = CrucibleV3Spec(symmetric_sub_control=True)
    blocks = {"dev 0-99": pack(spec, R.DEV_SEEDS), "2000-2199": pack(spec, range(2000, 2200)),
              "8000-8199": pack(spec, range(8000, 8200))}
    bayes = {k: ceiling(spec, d) for k, d in blocks.items()}
    out = {}
    for s in R.SEARCH_SEEDS:
        full = M.fit_variant_on_dev(*blocks["dev 0-99"], spec, use_ultrastable=True, n_trials=R.TUNING_TRIALS, search_seed=s)
        nou = M.fit_variant_on_dev(*blocks["dev 0-99"], spec, use_ultrastable=False, n_trials=R.TUNING_TRIALS, search_seed=s)
        out[str(s)] = {"full_tuned_ultra_gain": round(full.params.ultra_gain, 4),
                       **{f"Full - NoUltrastable, {k}": round(pct(full, d, spec, bayes[k]) - pct(nou, d, spec, bayes[k]), 4)
                          for k, d in blocks.items()}}
    return out


def same_weights():
    spec = CrucibleV3Spec()
    blocks = {"dev 0-99": pack(spec, R.DEV_SEEDS), "1000-1999": pack(spec, range(1000, 2000)),
              "7000-7999": pack(spec, range(7000, 8000))}
    bayes = {k: ceiling(spec, d) for k, d in blocks.items()}
    out = {}
    for s in R.SEARCH_SEEDS:
        full = M.fit_variant_on_dev(*blocks["dev 0-99"], spec, n_trials=R.TUNING_TRIALS, search_seed=s)
        p = full.params
        variants = {"swap off": M(params=p, spec=spec, use_conductance_swap=False),
                    "ultra_gain = 0": M(params=dataclasses.replace(p, ultra_gain=0.0), spec=spec),
                    "prime_gain = 0": M(params=dataclasses.replace(p, prime_gain=0.0), spec=spec),
                    "both gains = 0": M(params=dataclasses.replace(p, ultra_gain=0.0, prime_gain=0.0), spec=spec)}
        row = {"tuned_ultra_gain": round(p.ultra_gain, 4), "tuned_prime_gain": round(p.prime_gain, 4)}
        for name, pol in variants.items():
            for k, d in blocks.items():
                row[f"Full - Full with {name}, {k}"] = round(pct(full, d, spec, bayes[k]) - pct(pol, d, spec, bayes[k]), 4)
        out[str(s)] = row
    return out


def main():
    out = {"note": __doc__, "symmetric_control_retuned": symmetric_control(), "same_weights_main_task": same_weights()}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "note"}, indent=1))


if __name__ == "__main__":
    main()
