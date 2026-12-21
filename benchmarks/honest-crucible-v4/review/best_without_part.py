#!/usr/bin/env python3
"""One measure for every part: Full against the best candidate without that part. CC0-1.0.

Usage (from benchmarks/honest-crucible-v4):
    python3 -B review/best_without_part.py review/best_without_part_results.json
Reads only the committed results files; no NumPy, under a second.

For each MycoNet part and each search seed (101, 202, 303), the MycoNet candidates that lack the
part are listed, and the one that scores best on the dev seeds 0..99 is picked. The candidates are
the MycoNet variants Gemini tuned (results_op60.json for Gemini's block 1000..1999,
review/fresh_block_results.json for dev and the fresh block 7000..7999), plus, for the swap and
the two gains, Full's own tuned weights with that part switched off and no retuning
(review/nesting_checks_results.json). NoConductance lacks the swap too, since the swap needs
conductance. The rivals (PerChannel-EMA and the others) lack every MycoNet part and are left out,
so the figures are measured within MycoNet. Full's lead over the picked candidate on the two
held-out blocks is reported, with each part's candidates, so a change to the sets shows in the
results. Picking on dev and scoring on held-out blocks treats every part alike, and a
candidate that a variant's own search missed can still be picked.

Also listed: the search misses that the same-weights candidates expose. When Full's weights with a
part off score better on dev than the variant Gemini tuned without that part, that variant's
search missed by the difference.
Figures are percentage points of the Bayes ceiling. Written by Claude (AI), technical lead,
2026-12-21, after the second independent review of Glion #7 proposed the measure.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FULL = "MycoNet-Full+Bias"
SEEDS = ("101", "202", "303")
SW_BLOCKS = (("dev", "dev 0-99"), ("gemini_block", "1000-1999"), ("fresh_block", "7000-7999"))

contrasts = json.loads((HERE / "review" / "fresh_block_results.json").read_text(encoding="utf-8"))[
    "per_seed_contrasts_pct"]
gemini = json.loads((HERE / "results_op60.json").read_text(encoding="utf-8"))["contenders"]
same = json.loads((HERE / "review" / "nesting_checks_results.json").read_text(encoding="utf-8"))[
    "same_weights_main_task"]


def tuned(variant):
    c = contrasts[f"{FULL} - {variant}"]
    gem = [a - b for a, b in zip(gemini[FULL]["search_seed_pcts"], gemini[variant]["search_seed_pcts"])]
    return {"dev": c["dev"], "gemini_block": gem, "fresh_block": c["fresh"]}


def same_weights(off):
    return {key: [same[s][f"Full - Full with {off}, {label}"] for s in SEEDS] for key, label in SW_BLOCKS}


CANDIDATES = {
    "conductance": {"NoConductance, tuned": tuned("MycoNet-NoConductance+Bias")},
    "Spitzenkorper filter": {"NoSpitzenkorper, tuned": tuned("MycoNet-NoSpitzenkorper+Bias")},
    "conductance swap": {"SignOnly, tuned": tuned("MycoNet-SignOnly+Bias"),
                         "NoConductance, tuned": tuned("MycoNet-NoConductance+Bias"),
                         "Full's weights, swap off": same_weights("swap off")},
    "ultrastable part": {"NoUltrastable, tuned": tuned("MycoNet-NoUltrastable+Bias"),
                         "NoPriming-NoUltra, tuned": tuned("MycoNet-NoPriming-NoUltra+Bias"),
                         "Full's weights, ultra_gain = 0": same_weights("ultra_gain = 0"),
                         "Full's weights, both gains = 0": same_weights("both gains = 0")},
    "priming": {"NoPriming, tuned": tuned("MycoNet-NoPriming+Bias"),
                "NoPriming-NoUltra, tuned": tuned("MycoNet-NoPriming-NoUltra+Bias"),
                "Full's weights, prime_gain = 0": same_weights("prime_gain = 0"),
                "Full's weights, both gains = 0": same_weights("both gains = 0")},
}
# (tuned variant, the same-weights candidate with exactly the same part or parts off)
FAMILIES = (("SignOnly, tuned", "Full's weights, swap off", "conductance swap"),
            ("NoUltrastable, tuned", "Full's weights, ultra_gain = 0", "ultrastable part"),
            ("NoPriming, tuned", "Full's weights, prime_gain = 0", "priming"),
            ("NoPriming-NoUltra, tuned", "Full's weights, both gains = 0", "ultrastable part"))


def r4(x):
    return round(x, 4)


best = {}
for part, cands in CANDIDATES.items():
    rows = []
    for i, seed in enumerate(SEEDS):
        name = min(cands, key=lambda n: cands[n]["dev"][i])  # smallest lead on dev = best candidate
        c = cands[name]
        rows.append({"search_seed": int(seed), "candidates": sorted(cands), "picked_on_dev": name,
                     "full_lead_dev": r4(c["dev"][i]),
                     "full_lead_gemini_block": r4(c["gemini_block"][i]),
                     "full_lead_fresh_block": r4(c["fresh_block"][i])})
    best[part] = rows

misses = []
for tuned_name, sw_name, part in FAMILIES:
    t, s = CANDIDATES[part][tuned_name], CANDIDATES[part][sw_name]
    for i, seed in enumerate(SEEDS):
        if t["dev"][i] > s["dev"][i]:
            misses.append({"variant": tuned_name.replace(", tuned", ""), "search_seed": int(seed),
                           "beaten_on_dev_by": sw_name, "miss": r4(t["dev"][i] - s["dev"][i])})

out = {
    "note": ("Full's lead over the best candidate without each part, picked on dev seeds 0..99; "
             "and the search misses that Full's weights with a part off expose. Percentage points "
             "of the Bayes ceiling. Computed from results_op60.json, review/fresh_block_results.json "
             "and review/nesting_checks_results.json."),
    "best_candidate_without_each_part": best,
    "search_misses_exposed_by_same_weights": misses,
}
text = json.dumps(out, indent=2) + "\n"
Path(sys.argv[1]).write_text(text, encoding="utf-8")
print(text, end="")
