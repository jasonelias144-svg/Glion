#!/usr/bin/env python3
"""Two robustness probes of Gemini's Honest Crucible v3, on the fresh block (seeds 3000 to 3999).

A. Tuning budget: refit PerChannel-EMA-Argmax, MycoNet-Full-Argmax and
   MycoNet-NoUltrastable with 120 and with 600 random-search trials (three
   search seeds each) and compare. Tests whether MycoNet's lead is an artefact
   of the 120-trial budget.
B. NC-3 retuned: Gemini's NC-3 reuses policies tuned on the asymmetric task.
   Here MycoNet-Full and MycoNet-NoUltrastable are tuned on the symmetric task
   itself (dev seeds 0 to 99) and scored on seeds 4000 to 4199.
Usage (from benchmarks/honest-crucible-v3):
    python3 review/probes.py review/probes_results.json
Needs NumPy; a few minutes. Written by Claude (AI), 2026-12-21. CC0-1.0.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from honest_crucible_v3.environment import CrucibleV3Spec, generate_episode_v3
from honest_crucible_v3.runner import stack_episodes, eval_policy_batch, DEV_SEEDS, paired_bootstrap_ci
from honest_crucible_v3.baselines import PerChannelEMAV3Policy
from honest_crucible_v3.myconet_v11 import MycoNetV11V3Policy
from honest_crucible_v3.bayes_optimal import BayesOptimalV3Policy
def pack(spec, seeds): return stack_episodes([generate_episode_v3(s, spec) for s in seeds])
out = {}
# Probe A: 5x tuning budget on the main task, held-out block 3000..3999
spec = CrucibleV3Spec(); dev = pack(spec, DEV_SEEDS); ev = pack(spec, range(3000, 4000))
bayes = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec), *ev, spec)))
for trials in (120, 600):
    sc = {}
    for s in (101, 202, 303):
        pc = PerChannelEMAV3Policy.fit_on_dev(*dev, spec, n_trials=trials, search_seed=s)
        my = MycoNetV11V3Policy.fit_variant_on_dev(*dev, spec, n_trials=trials, search_seed=s)
        nu = MycoNetV11V3Policy.fit_variant_on_dev(*dev, spec, use_ultrastable=False, n_trials=trials, search_seed=s)
        for k, p in (("pc", pc), ("my", my), ("nu", nu)):
            sc.setdefault(k, []).append(eval_policy_batch(p, *ev, spec))
    m = {k: np.mean(np.stack(v), axis=0) for k, v in sc.items()}
    out[f"A_trials{trials}"] = {
        "pct": {k: round(100*float(np.mean(v))/bayes, 3) for k, v in m.items()},
        "my_minus_pc": paired_bootstrap_ci(100*(m["my"]-m["pc"])/bayes),
        "my_minus_noultra": paired_bootstrap_ci(100*(m["my"]-m["nu"])/bayes)}
    print("A", trials, json.dumps(out[f"A_trials{trials}"]), flush=True)
# Probe B: NC-3 with policies retuned on the symmetric task itself
s3 = CrucibleV3Spec(symmetric_sub_control=True); dev3 = pack(s3, DEV_SEEDS); ev3 = pack(s3, range(4000, 4200))
b3 = float(np.mean(eval_policy_batch(BayesOptimalV3Policy(s3), *ev3, s3)))
f = []; n = []
for s in (101, 202, 303):
    f.append(eval_policy_batch(MycoNetV11V3Policy.fit_variant_on_dev(*dev3, s3, search_seed=s), *ev3, s3))
    n.append(eval_policy_batch(MycoNetV11V3Policy.fit_variant_on_dev(*dev3, s3, use_ultrastable=False, search_seed=s), *ev3, s3))
fm, nm = np.mean(np.stack(f), axis=0), np.mean(np.stack(n), axis=0)
out["B_nc3_retuned"] = {"full_pct": round(100*float(np.mean(fm))/b3, 3), "noultra_pct": round(100*float(np.mean(nm))/b3, 3),
    "full_minus_noultra": paired_bootstrap_ci(100*(fm-nm)/b3)}
print("B", json.dumps(out["B_nc3_retuned"]))
Path(sys.argv[1]).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
