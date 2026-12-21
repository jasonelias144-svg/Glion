"""Claude's check of Gemini's OP-60 on seeds it never touched, and of the search's own error.

Usage (from benchmarks/honest-crucible-v4):
    python3 -B review/fresh_block.py review/fresh_block_results.json
Needs NumPy; about three minutes. Gemini's code is imported unchanged.

1. Gemini's frozen run_benchmark, unchanged, with the held-out block moved to 7000..7999 and the
   negative-control seeds to 8000..8199; scored with Gemini's own preregistered P1..P6 rules.
2. Search spread: each contrast per search seed (101, 202, 303), on dev 0..99 and on 7000..7999.
   prime_gain = 0 and ultra_gain = 0 switch those parts off exactly and both ranges include 0, so
   NoPriming, NoUltra and NoPriming-NoUltra are special cases of Full (and NoPriming-NoUltra of
   NoUltra and of NoPriming). A nested variant scoring above the one that contains it on dev is a
   search miss, not a mechanism.
Written by Claude (AI), technical lead, 2026-12-21. CC0-1.0.
"""
import json
import sys
from pathlib import Path

import numpy as np

pkg_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pkg_root))
OUT = Path(sys.argv[1])
import honest_crucible_v4_op60.runner as R  # noqa: E402
from honest_crucible_v4_op60.environment import CrucibleV3Spec, generate_episode_v3  # noqa: E402
from honest_crucible_v4_op60.bayes_optimal import BayesOptimalV3Policy  # noqa: E402
import verify_op60 as V  # noqa: E402

FRESH = tuple(range(7000, 8000))
FRESH_NC = tuple(range(8000, 8200))
assert not set(FRESH) & set(R.HELDOUT_SEEDS) and not set(FRESH_NC) & set(R.NEG_CONTROL_SEEDS)

# Part 1: Gemini's runner on the fresh blocks.
R.HELDOUT_SEEDS, R.NEG_CONTROL_SEEDS = FRESH, FRESH_NC
fresh = R.run_benchmark(dev_only=False)
assert fresh["eval_seed_range"] == [7000, 7999] and fresh["neg_control_seed_range"] == [8000, 8199]
scores = V.score_preregistered_predictions(fresh)

# Part 2: per-seed contrasts, dev and fresh.
spec = CrucibleV3Spec()
dev = R.stack_episodes([generate_episode_v3(s, spec) for s in R.DEV_SEEDS])
ev = R.stack_episodes([generate_episode_v3(s, spec) for s in FRESH])
bayes = {k: float(np.mean(R.eval_policy_batch(BayesOptimalV3Policy(spec), *d, spec))) for k, d in (("dev", dev), ("fresh", ev))}
factories = {n: f for n, f, tunable in R._build_contender_factories(spec, *dev, R.TUNING_TRIALS) if tunable}
per = {n: {} for n in factories}
for n, f in factories.items():
    for s in R.SEARCH_SEEDS:
        pol = f(s)
        per[n][s] = {k: R.eval_policy_batch(pol, *d, spec) for k, d in (("dev", dev), ("fresh", ev))}
pct = {n: {str(s): {k: round(100 * float(np.mean(v)) / bayes[k], 4) for k, v in r.items()} for s, r in per[n].items()} for n in per}
contrasts = [("MycoNet-Full+Bias", "PerChannel-EMA+Bias"), ("MycoNet-Full+Bias", "MycoNet-NoUltrastable+Bias"),
             ("MycoNet-Full+Bias", "MycoNet-SignOnly+Bias"), ("MycoNet-Full+Bias", "MycoNet-NoPriming+Bias"),
             ("MycoNet-Full+Bias", "MycoNet-NoSpitzenkorper+Bias"), ("MycoNet-Full+Bias", "MycoNet-NoConductance+Bias"),
             ("MycoNet-Full+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
             ("MycoNet-NoUltrastable+Bias", "MycoNet-NoPriming-NoUltra+Bias")]
spread = {}
for a, b in contrasts:
    spread[f"{a} - {b}"] = {k: [round(pct[a][str(s)][k] - pct[b][str(s)][k], 4) for s in R.SEARCH_SEEDS] for k in ("dev", "fresh")}
nested = [("MycoNet-Full+Bias", "MycoNet-NoPriming+Bias"), ("MycoNet-Full+Bias", "MycoNet-NoUltrastable+Bias"),
          ("MycoNet-Full+Bias", "MycoNet-NoPriming-NoUltra+Bias"), ("MycoNet-NoUltrastable+Bias", "MycoNet-NoPriming-NoUltra+Bias"),
          ("MycoNet-NoPriming+Bias", "MycoNet-NoPriming-NoUltra+Bias")]
misses = [{"superset": a, "subset": b, "search_seed": s, "dev_gap_pct": round(pct[a][str(s)]["dev"] - pct[b][str(s)]["dev"], 4)}
          for a, b in nested for s in R.SEARCH_SEEDS if pct[b][str(s)]["dev"] > pct[a][str(s)]["dev"]]
out = {"note": __doc__, "fresh_run_gemini_runner": fresh, "preregistered_scores_on_fresh": scores,
       "per_seed_pct_of_bayes": pct, "per_seed_contrasts_pct": spread, "nested_search_misses_on_dev": misses}
OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
for k, v in spread.items():
    print(k, v)
print("nested misses on dev:", len(misses), misses)
print({k: fresh["paired_bootstrap_95ci_pct"][k]["mean_diff_pct"] for k in fresh["paired_bootstrap_95ci_pct"]})
print(fresh["negative_controls"])
