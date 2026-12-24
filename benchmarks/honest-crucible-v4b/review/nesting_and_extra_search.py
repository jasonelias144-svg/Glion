"""Reviewer's checks (exploratory, not preregistered) on OP-60b.

1. Exactness of nesting: with gain 0, the superset variant's actions equal the
   nested variant's actions exactly, on dev, 9000..9999 and 11000..11999.
2. Extra-search control: the core searched again from its own best settings
   (warm start, 240 trials), with the same and with a different search seed,
   compared with the core itself. If this "core + extra search" gains on
   held-out, part of the nested contrasts' gains (B3, B4, B5) can be the
   superset's extra search rather than the added part.

Usage (from benchmarks/honest-crucible-v4b):
    python3 -B review/nesting_and_extra_search.py review/nesting_and_extra_search_results.json
Needs NumPy; about five minutes. Gemini's code is imported unchanged.

Written by the first independent reviewer of Glion #9 (an AI review session),
2026-12-24, and brought into this folder by Claude (AI), technical lead, who changed
its paths and wrote this header (its usage, running time, credit and the
CC0-1.0 licence of the folder); its code is otherwise as the reviewer
wrote it.
"""
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np

pkg = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pkg))
OUT = Path(sys.argv[1])
import op60b_nested as N  # noqa: E402
from honest_crucible_v4_op60.bayes_optimal import BayesOptimalV3Policy  # noqa: E402
from honest_crucible_v4_op60.environment import CrucibleV3Spec, generate_episode_v3  # noqa: E402
from honest_crucible_v4_op60.myconet_v11_bias import MycoNetV11BiasPolicy  # noqa: E402
from honest_crucible_v4_op60.runner import eval_policy_batch, stack_episodes  # noqa: E402

spec = CrucibleV3Spec()
u = spec.utility_matrix_joint()
blocks = {
    "dev": stack_episodes([generate_episode_v3(s, spec) for s in N.DEV_SEEDS]),
    "9000": stack_episodes([generate_episode_v3(s, spec) for s in range(9000, 10000)]),
    "11000": stack_episodes([generate_episode_v3(s, spec) for s in range(11000, 12000)]),
}
bayes = {k: float(np.mean(eval_policy_batch(BayesOptimalV3Policy(spec), o, h, spec))) for k, (o, h) in blocks.items()}
dev_obs, dev_hid = blocks["dev"]


def mk(params, priming, ultra):
    return MycoNetV11BiasPolicy(params=params, spec=spec, use_polarity_track=True, use_conductance_swap=True,
                                use_priming=priming, use_ultrastable=ultra, use_spitzenkorper=True,
                                use_conductance=True, name="x")


def fit(priming, ultra, seed, warm=()):
    return N.fit_myconet_warm_started(dev_obs, dev_hid, spec, use_conductance_swap=True, use_priming=priming,
                                      use_ultrastable=ultra, name="x", search_seed=seed, warm_starts=warm)


exact = []
ep = {k: {"core": [], "ctrl_same": [], "ctrl_diff": [], "nop": [], "nou": []} for k in ("9000", "11000")}
for s in N.SEARCH_SEEDS:
    base, d_base = fit(False, False, s)
    pbz = dataclasses.replace(base.params, prime_gain=0.0, ultra_gain=0.0)
    nou, d_nou = fit(True, False, s, (pbz,))
    nop, d_nop = fit(False, True, s, (pbz,))
    pnz = dataclasses.replace(nou.params, ultra_gain=0.0)
    ppz = dataclasses.replace(nop.params, prime_gain=0.0)
    # (subset policy, its dev score, superset flags, zero-gain params)
    checks = [("core in NoUltrastable", base, d_base, (True, False), pbz),
              ("core in NoPriming", base, d_base, (False, True), pbz),
              ("core in Full", base, d_base, (True, True), pbz),
              ("NoUltrastable in Full", nou, d_nou, (True, True), pnz),
              ("NoPriming in Full", nop, d_nop, (True, True), ppz)]
    for label, sub, d_sub, flags, pz in checks:
        sup = mk(pz, *flags)
        row = {"seed": s, "check": label}
        for k, (o, h) in blocks.items():
            a_sub, a_sup = sub.run_batch(o), sup.run_batch(o)
            row[k] = bool(np.array_equal(a_sub, a_sup))
        row["dev_score_equal"] = float(np.mean(u[mk(pz, *flags).run_batch(dev_obs), dev_hid])) == d_sub
        exact.append(row)
    ctrl_same, _ = fit(False, False, s, (pbz,))
    ctrl_diff, _ = fit(False, False, s + 50, (pbz,))
    for k in ("9000", "11000"):
        o, h = blocks[k]
        for name, pol in (("core", base), ("ctrl_same", ctrl_same), ("ctrl_diff", ctrl_diff), ("nop", nop), ("nou", nou)):
            ep[k][name].append(eval_policy_batch(pol, o, h, spec))
    print("seed", s, "done", flush=True)

out = {"exact_nesting": exact, "all_exact": all(r["dev"] and r["9000"] and r["11000"] and r["dev_score_equal"] for r in exact)}
for k in ("9000", "11000"):
    for a in ("ctrl_same", "ctrl_diff", "nop", "nou"):
        diff = 100.0 * (np.stack(ep[k][a]) - np.stack(ep[k]["core"])) / bayes[k]
        tw = N.two_way_bootstrap_ci(diff)
        out[f"{k}: {a} - core"] = {x: tw[x] for x in ("mean_diff_pct", "twoway_ci95_low_pct", "twoway_ci95_high_pct",
                                                    "seeds_gt_zero", "per_seed_mean_diffs_pct")}
OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "exact_nesting"}, indent=1))
