#!/usr/bin/env python3
"""Is the ultrastable part's gain a stand-in for a static REPAIR bias?

The first independent reviewer of Glion #6 proposed this control and the method
(their script is in their review comment); this is that probe, restructured,
with a self-check. MycoNet has no static per-channel bias, while
PerChannel-EMA has one, so MycoNet-NoUltrastable loses both the ultrastable
mechanism and MycoNet's only bias toward REPAIR. Here a fourth variant,
MycoNet-NoUltrastable plus one tuned constant added to the REPAIR score at the
final choice, separates the two.

- Gemini's code is unchanged: the bias is added by wrapping NumPy's argmax for
  the one call that makes the final choice in run_batch (a 4-wide score,
  axis 1). The self-check below confirms that a bias of 0 reproduces Gemini's
  actions exactly, and that a bias of +100 or -100 gives REPAIR on every step
  or on none.
- Tuning follows Gemini's fit_variant_on_dev: 120 random-search trials on dev
  seeds 0 to 99, Gemini's parameter ranges, search seeds 101, 202 and 303,
  plus one extra draw per trial for the bias, from -0.10 to 0.40
  (PerChannel-EMA's range for that channel). Because of the extra draw, the
  candidates are not identical to the other variants' after the first trial.

Usage (from benchmarks/honest-crucible-v3):
    python3 review/bias_probe.py review/bias_probe_results.json
Needs NumPy; a few minutes. Written by Claude (AI), technical lead,
2026-12-21, after the reviewer's probe. CC0-1.0.
"""
import contextlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import honest_crucible_v3.myconet_v11 as myconet  # noqa: E402
from honest_crucible_v3.baselines import PerChannelEMAV3Policy  # noqa: E402
from honest_crucible_v3.bayes_optimal import BayesOptimalV3Policy  # noqa: E402
from honest_crucible_v3.environment import CrucibleV3Spec, generate_episode_v3  # noqa: E402
from honest_crucible_v3.myconet_v11 import MycoNetV11V3Policy, MycoNetV3Params  # noqa: E402
from honest_crucible_v3.runner import DEV_SEEDS, eval_policy_batch, paired_bootstrap_ci, stack_episodes  # noqa: E402

SEARCH_SEEDS = (101, 202, 303)
TRIALS = 120
BLOCKS = (1000, 3000, 5000)  # Gemini's block, this review's fresh block, the reviewer's block
# Gemini's ranges, in MycoNetV3Params order (eu_beta is not drawn for argmax variants).
RANGES = [(0.25, 0.88), (0.0, 0.35), (0.05, 0.65), (0.05, 0.50), (0.05, 0.70), (0.05, 0.75),
          (0.04, 0.45), (0.0, 0.65), (0.04, 0.32), (0.01, 0.25), (0.30, 0.85), (0.0, 0.75)]

SPEC = CrucibleV3Spec()
U = SPEC.utility_matrix_joint()


class _BiasedArgmax:
    """Stands in for NumPy inside myconet_v11; adds the bias only to the final choice."""

    def __init__(self, bias):
        self._bias = np.array([0.0, 0.0, 0.0, bias])

    def __getattr__(self, name):
        if name != "argmax":
            return getattr(np, name)

        def argmax(a, axis=None, **kw):
            if axis == 1 and np.ndim(a) == 2 and np.shape(a)[1] == 4:
                return np.argmax(a + self._bias, axis=1, **kw)
            return np.argmax(a, axis=axis, **kw)
        return argmax


@contextlib.contextmanager
def repair_bias(bias):
    myconet.np = _BiasedArgmax(bias)
    try:
        yield
    finally:
        myconet.np = np


def pack(seeds):
    return stack_episodes([generate_episode_v3(s, SPEC) for s in seeds])


def actions(params, obs, bias, **flags):
    pol = MycoNetV11V3Policy(params, spec=SPEC, **flags)
    with repair_bias(bias):
        return pol.run_batch(obs)


def fit_noultra_bias(dev, seed):
    rng = np.random.default_rng(seed)
    obs, hid = dev
    best = (MycoNetV3Params(), 0.0)
    best_score = float(np.mean(U[actions(best[0], obs, best[1], use_ultrastable=False), hid]))
    for _ in range(TRIALS - 1):
        cand = (MycoNetV3Params(*[float(rng.uniform(lo, hi)) for lo, hi in RANGES]),
                float(rng.uniform(-0.10, 0.40)))
        sc = float(np.mean(U[actions(cand[0], obs, cand[1], use_ultrastable=False), hid]))
        if sc > best_score:
            best_score, best = sc, cand
    return best


def self_check(dev):
    """A bias of 0 must reproduce Gemini's run_batch exactly, and the bias must
    reach the final choice: +100 gives REPAIR (action 3) on every step, -100 on
    none. (The second independent reviewer of Glion #6 suggested the second
    check, since a bias of 0 cannot show that the wrapper is reached.)"""
    obs, _ = dev
    for flags in ({}, {"use_ultrastable": False}):
        pol = MycoNetV11V3Policy(MycoNetV3Params(), spec=SPEC, **flags)
        assert np.array_equal(pol.run_batch(obs), actions(MycoNetV3Params(), obs, 0.0, **flags)), flags
        assert np.all(actions(MycoNetV3Params(), obs, 100.0, **flags) == 3), flags
        assert not np.any(actions(MycoNetV3Params(), obs, -100.0, **flags) == 3), flags
    assert myconet.np is np


def main():
    dev = pack(DEV_SEEDS)
    self_check(dev)
    fitted = {}
    for s in SEARCH_SEEDS:
        fitted[s] = {
            "Full": MycoNetV11V3Policy.fit_variant_on_dev(*dev, SPEC, search_seed=s),
            "NoUltra": MycoNetV11V3Policy.fit_variant_on_dev(*dev, SPEC, use_ultrastable=False, search_seed=s),
            "PerChannel": PerChannelEMAV3Policy.fit_on_dev(*dev, SPEC, search_seed=s),
            "NoUltra+bias": fit_noultra_bias(dev, s),
        }
    out = {"self_check": "a bias of 0 reproduces Gemini's actions exactly; +100 and -100 give REPAIR on every step and on none",
           "repair_bias_per_search_seed": {str(s): round(fitted[s]["NoUltra+bias"][1], 4) for s in SEARCH_SEEDS},
           "blocks": {}}
    for first in BLOCKS:
        ev = pack(range(first, first + 1000))
        bayes = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(SPEC), *ev, SPEC)))
        per = {k: [] for k in ("Full", "NoUltra", "PerChannel", "NoUltra+bias")}
        for s in SEARCH_SEEDS:
            for k in ("Full", "NoUltra", "PerChannel"):
                per[k].append(eval_policy_batch(fitted[s][k], *ev, SPEC))
            params, bias = fitted[s]["NoUltra+bias"]
            per["NoUltra+bias"].append(np.mean(U[actions(params, ev[0], bias, use_ultrastable=False), ev[1]], axis=1))
        m = {k: np.mean(np.stack(v), axis=0) for k, v in per.items()}

        def diff(a, b):
            return paired_bootstrap_ci(100.0 * (m[a] - m[b]) / bayes)
        out["blocks"][f"{first}-{first + 999}"] = {
            "pct_of_bayes": {k: round(100.0 * float(np.mean(v)) / bayes, 3) for k, v in m.items()},
            "Full - NoUltra": diff("Full", "NoUltra"),
            "NoUltra+bias - NoUltra": diff("NoUltra+bias", "NoUltra"),
            "Full - NoUltra+bias": diff("Full", "NoUltra+bias"),
            "NoUltra+bias - PerChannel": diff("NoUltra+bias", "PerChannel"),
            "Full - PerChannel": diff("Full", "PerChannel"),
        }
        print(first, json.dumps(out["blocks"][f"{first}-{first + 999}"]), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
