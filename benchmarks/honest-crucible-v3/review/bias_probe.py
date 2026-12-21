#!/usr/bin/env python3
"""How much of the ultrastable part's gain could a constant REPAIR bias give?

MycoNet v1.1 has no static per-channel bias, while PerChannel-EMA has one, so
MycoNet-NoUltrastable loses both the ultrastable mechanism and MycoNet's only
bias toward REPAIR. This probe adds a fourth variant, MycoNet-NoUltrastable
plus one tuned constant on the REPAIR score at the final choice, and compares
it with Full and NoUltrastable on the main task and on the symmetric control.

The first independent reviewer of Glion #6 proposed the control; the fourth
found that the first version of this script drew the bias from the same random
generator as the twelve parameters, so the bias variant searched different
candidates from Full and NoUltrastable. This version fixes that:

- Gemini's code is unchanged. The bias is added by wrapping NumPy's argmax for
  the one call that makes the final choice in run_batch (a 4-wide score,
  axis 1).
- The twelve parameters are drawn exactly as Gemini's fit_variant_on_dev draws
  them (same generator, ranges and order, 120 trials, search seeds 101, 202
  and 303, dev seeds 0 to 99), so every variant searches the same candidates.
  The bias comes from a separate generator. Four bias generators are run,
  because the generator alone moves the result, and two bias ranges, because
  the range does too: -0.10 to 0.40 (the first reviewer's range, the rival's
  own range for its REPAIR bias, which the fourth reviewer reused) and -0.10
  to 0.80 (the second reviewer's widened range). The likely reason the wider
  range does worse, not measured here, is that fewer candidates get a useful
  bias.
- Each bias generator is reused for all three search seeds, and both ranges
  use the same uniform draws, so a wide-range bias is 1.8 times the
  narrow-range one plus 0.08.
- Self-checks: with a bias range of zero width, the fit draws every bias from
  its own generator and returns NoUltrastable's tuned parameters exactly, for
  each search seed (drawing the bias from the parameters' generator would fail
  this); a bias of 0 reproduces Gemini's actions; +100 gives REPAIR on every
  step and -100 on none.
- "Bias itself" is the tuned variant scored with its bias against the same
  parameters with the bias set to 0.

Usage (from benchmarks/honest-crucible-v3):
    python3 review/bias_probe.py review/bias_probe_results.json
Needs NumPy; about ten minutes on four cores. Written by Claude (AI), technical lead,
2026-12-21. CC0-1.0.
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
BIAS_GENERATORS = (11, 22, 33, 44)
BIAS_RANGES = {"narrow": (-0.10, 0.40), "wide": (-0.10, 0.80)}
TRIALS = 120
MAIN_BLOCKS = (1000, 3000, 5000)  # Gemini's block, this review's fresh block, the first reviewer's block
NC3_CARRIED = 2000                # Gemini's NC-3 seeds, policies tuned on the main task
NC3_RETUNED = 4000                # policies tuned on the symmetric task's own dev seeds
# Gemini's ranges, in MycoNetV3Params order (eu_beta is not drawn for argmax variants).
RANGES = [(0.25, 0.88), (0.0, 0.35), (0.05, 0.65), (0.05, 0.50), (0.05, 0.70), (0.05, 0.75),
          (0.04, 0.45), (0.0, 0.65), (0.04, 0.32), (0.01, 0.25), (0.30, 0.85), (0.0, 0.75)]

MAIN = CrucibleV3Spec()
SYM = CrucibleV3Spec(symmetric_sub_control=True)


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


def pack(spec, seeds):
    return stack_episodes([generate_episode_v3(s, spec) for s in seeds])


def actions(spec, params, obs, bias, **flags):
    pol = MycoNetV11V3Policy(params, spec=spec, **flags)
    with repair_bias(bias):
        return pol.run_batch(obs)


def utilities(spec, params, bias, data):
    obs, hid = data
    return np.mean(spec.utility_matrix_joint()[actions(spec, params, obs, bias, use_ultrastable=False), hid], axis=1)


def fit_noultra_bias(spec, dev, seed, generator, bias_range):
    """Gemini's search for NoUltrastable, with a bias from its own generator."""
    rng = np.random.default_rng(seed)
    brng = np.random.default_rng(generator)
    best = (MycoNetV3Params(), 0.0)
    best_score = float(np.mean(utilities(spec, *best, dev)))
    for _ in range(TRIALS - 1):
        params = MycoNetV3Params(*[float(rng.uniform(lo, hi)) for lo, hi in RANGES])
        bias = float(brng.uniform(*bias_range))
        sc = float(np.mean(utilities(spec, params, bias, dev)))
        if sc > best_score:
            best_score, best = sc, (params, bias)
    return best


def self_check(dev_main, dev_sym):
    obs = dev_main[0]
    for flags in ({}, {"use_ultrastable": False}):
        pol = MycoNetV11V3Policy(MycoNetV3Params(), spec=MAIN, **flags)
        assert np.array_equal(pol.run_batch(obs), actions(MAIN, MycoNetV3Params(), obs, 0.0, **flags)), flags
        assert np.all(actions(MAIN, MycoNetV3Params(), obs, 100.0, **flags) == 3), flags
        assert not np.any(actions(MAIN, MycoNetV3Params(), obs, -100.0, **flags) == 3), flags
    for spec, dev in ((MAIN, dev_main), (SYM, dev_sym)):
        for seed in SEARCH_SEEDS:
            gemini = MycoNetV11V3Policy.fit_variant_on_dev(*dev, spec, use_ultrastable=False, search_seed=seed)
            params, bias = fit_noultra_bias(spec, dev, seed, BIAS_GENERATORS[0], (0.0, 0.0))
            assert params == gemini.params and bias == 0.0, ("matched candidates", seed)
    assert myconet.np is np


def mean_over_seeds(arrays):
    return np.mean(np.stack(arrays), axis=0)


def compare(spec, data, full, noultra, biased, rival=None):
    """Per-episode utilities averaged over search seeds, and paired differences in % of the ceiling."""
    bayes = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec), *data, spec)))
    m = {"Full": mean_over_seeds([eval_policy_batch(p, *data, spec) for p in full]),
         "NoUltra": mean_over_seeds([eval_policy_batch(p, *data, spec) for p in noultra]),
         "NoUltra+bias": mean_over_seeds([utilities(spec, p, b, data) for p, b in biased]),
         "NoUltra+bias, bias set to 0": mean_over_seeds([utilities(spec, p, 0.0, data) for p, _ in biased])}
    if rival is not None:
        m["PerChannel"] = mean_over_seeds([eval_policy_batch(p, *data, spec) for p in rival])

    def diff(a, b):
        return paired_bootstrap_ci(100.0 * (m[a] - m[b]) / bayes)
    out = {"pct_of_bayes": {k: round(100.0 * float(np.mean(v)) / bayes, 3) for k, v in m.items()},
           "ablation costs (Full - NoUltra)": diff("Full", "NoUltra"),
           "bias variant recovers (NoUltra+bias - NoUltra)": diff("NoUltra+bias", "NoUltra"),
           "trace over the bias (Full - NoUltra+bias)": diff("Full", "NoUltra+bias"),
           "bias itself (NoUltra+bias - same parameters, bias 0)": diff("NoUltra+bias", "NoUltra+bias, bias set to 0")}
    if rival is not None:
        out["NoUltra+bias - PerChannel"] = diff("NoUltra+bias", "PerChannel")
    return out


def span(results, key):
    vals = [r[key]["mean_diff_pct"] for r in results]
    return [round(min(vals), 3), round(max(vals), 3)]


def run_range(bias_range, dev_main, dev_sym, fits, rival):
    biased = {tag: {g: [fit_noultra_bias(spec, dev, s, g, bias_range) for s in SEARCH_SEEDS] for g in BIAS_GENERATORS}
              for spec, dev, tag in ((MAIN, dev_main, "main"), (SYM, dev_sym, "symmetric"))}
    out = {"bias_range": list(bias_range),
           "tuned_biases": {tag: {str(g): [round(b, 4) for _, b in biased[tag][g]] for g in BIAS_GENERATORS}
                            for tag in ("main", "symmetric")},
           "main_task": {}, "symmetric_carried_over": {}, "symmetric_retuned": {}}
    for first in MAIN_BLOCKS:
        data = pack(MAIN, range(first, first + 1000))
        out["main_task"][f"{first}-{first + 999}"] = {
            str(g): compare(MAIN, data, fits["main"]["Full"], fits["main"]["NoUltra"], biased["main"][g], rival)
            for g in BIAS_GENERATORS}
    carried = pack(SYM, range(NC3_CARRIED, NC3_CARRIED + 200))
    retuned = pack(SYM, range(NC3_RETUNED, NC3_RETUNED + 200))
    for g in BIAS_GENERATORS:
        out["symmetric_carried_over"][str(g)] = compare(
            SYM, carried, fits["main"]["Full"], fits["main"]["NoUltra"], biased["main"][g])
        out["symmetric_retuned"][str(g)] = compare(
            SYM, retuned, fits["symmetric"]["Full"], fits["symmetric"]["NoUltra"], biased["symmetric"][g])
    keys = ["ablation costs (Full - NoUltra)", "bias variant recovers (NoUltra+bias - NoUltra)",
            "trace over the bias (Full - NoUltra+bias)", "bias itself (NoUltra+bias - same parameters, bias 0)"]
    main_runs = [r for blk in out["main_task"].values() for r in blk.values()]
    out["summary_min_max_mean_diff_pct"] = {
        "main_task (3 blocks x 4 generators)": {k: span(main_runs, k) for k in keys + ["NoUltra+bias - PerChannel"]},
        "symmetric_carried_over (4 generators)": {k: span(out["symmetric_carried_over"].values(), k) for k in keys},
        "symmetric_retuned (4 generators)": {k: span(out["symmetric_retuned"].values(), k) for k in keys},
    }
    out["trace_over_bias_intervals_main_task"] = {
        "above zero": sum(r[keys[2]]["ci95_low_pct"] > 0 for r in main_runs),
        "include zero": sum(r[keys[2]]["ci95_low_pct"] <= 0 <= r[keys[2]]["ci95_high_pct"] for r in main_runs),
        "below zero": sum(r[keys[2]]["ci95_high_pct"] < 0 for r in main_runs),
    }
    return out


def main():
    dev_main, dev_sym = pack(MAIN, DEV_SEEDS), pack(SYM, DEV_SEEDS)
    self_check(dev_main, dev_sym)
    fits = {tag: {"Full": [MycoNetV11V3Policy.fit_variant_on_dev(*dev, spec, search_seed=s) for s in SEARCH_SEEDS],
                  "NoUltra": [MycoNetV11V3Policy.fit_variant_on_dev(*dev, spec, use_ultrastable=False, search_seed=s)
                              for s in SEARCH_SEEDS]}
            for spec, dev, tag in ((MAIN, dev_main, "main"), (SYM, dev_sym, "symmetric"))}
    rival = [PerChannelEMAV3Policy.fit_on_dev(*dev_main, MAIN, search_seed=s) for s in SEARCH_SEEDS]
    out = {"self_check": ("with a zero-width bias range the fit returns NoUltrastable's parameters exactly for "
                          "each search seed; a bias of 0 reproduces Gemini's actions; +100 and -100 give REPAIR "
                          "on every step and on none"),
           "bias_generators": list(BIAS_GENERATORS), "ranges": {}}
    for name, bias_range in BIAS_RANGES.items():
        out["ranges"][name] = run_range(bias_range, dev_main, dev_sym, fits, rival)
        print(name, json.dumps(out["ranges"][name]["summary_min_max_mean_diff_pct"]),
              json.dumps(out["ranges"][name]["trace_over_bias_intervals_main_task"]), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
