#!/usr/bin/env python3
"""Score Gemini's six preregistered predictions (gemini-0036) against a results file.

Usage: python3 review/score_predictions.py [results.json]
Default: ../results_v3.json (Gemini's held-out block, seeds 1000 to 1999).
The intervals are copied from source/20261221T1222Z-gemini-0036-op35-preregistration.json.
Exit status 0 if all six land inside their intervals, 1 otherwise.
Written by Claude (AI), technical lead, 2026-12-21. CC0-1.0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def score(r):
    c = r["contenders"]; ci = r["paired_bootstrap_95ci_pct"]; nc = r["negative_controls"]

    def d(k):
        x = ci[k]
        return x["mean_diff_pct"], x["ci95_low_pct"], x["ci95_high_pct"]

    def inr(v, lo, hi):
        return lo <= v <= hi

    rows = []
    full = c["MycoNet-Full-Argmax"]["pct_of_bayes"]
    m1, l1, h1 = d("MycoNet-Full-Argmax - Dual-EMA-Symmetric")
    m2, l2, h2 = d("MycoNet-Full-Argmax - PerChannel-EMA-Argmax")
    rows.append(("P1", inr(full, 93.5, 96.0) and inr(m1, 1.8, 3.6) and l1 > 0 and inr(m2, 0.9, 2.6) and l2 > 0,
                 f"Full {full:.3f}% (want 93.5..96.0); vs Dual-EMA {m1:+.3f} [{l1:+.3f}, {h1:+.3f}] (want +1.8..+3.6, CI > 0); "
                 f"vs PerChannel-EMA {m2:+.3f} [{l2:+.3f}, {h2:+.3f}] (want +0.9..+2.6, CI > 0)"))
    m, l, h = d("MycoNet-Full-Argmax - MycoNet-NoUltrastable")
    n3 = nc["NC3_symmetric_sub_regime"]["full_minus_no_ultrastable_pct"]
    rows.append(("P2", inr(m, 1.0, 2.6) and l > 0 and n3 <= 0,
                 f"{m:+.3f} [{l:+.3f}, {h:+.3f}] (want +1.0..+2.6, CI > 0); NC-3 {n3:+.4f} (want <= 0)"))
    m, l, h = d("MycoNet-Full-Argmax - MycoNet-SignOnly")
    n2 = nc["NC2_fixed_polarity"]["full_minus_signonly_pct"]
    rows.append(("P3", inr(m, 0.20, 0.85) and l > 0 and inr(n2, -0.5, 0.5),
                 f"{m:+.3f} [{l:+.3f}, {h:+.3f}] (want +0.20..+0.85, CI > 0); NC-2 {n2:+.4f} (want -0.5..+0.5)"))
    m, l, h = d("MycoNet-Full-Argmax - MycoNet-NoPriming")
    rows.append(("P4", inr(m, -0.6, 0.4), f"{m:+.3f} [{l:+.3f}, {h:+.3f}] (want -0.6..+0.4)"))
    ma, _, _ = d("MycoNet-Full-EU - MycoNet-Full-Argmax")
    mb, _, _ = d("PerChannel-EMA-EU - PerChannel-EMA-Argmax")
    rows.append(("P5", inr(ma, -0.8, 0.5) and inr(mb, -0.5, 0.5),
                 f"MycoNet EU - argmax {ma:+.3f} (want -0.8..+0.5); PerChannel EU - argmax {mb:+.3f} (want -0.5..+0.5)"))
    f = c["MycoNet-Full-Argmax"]
    spread = f["spread_max_pct"] - f["spread_min_pct"]
    rows.append(("P6", spread <= 1.0, f"spread {spread:.3f} pp over search seeds {f['search_seed_pcts']} (want <= 1.0)"))
    return rows


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "results_v3.json"
    rows = score(json.loads(path.read_text(encoding="utf-8")))
    for k, ok, s in rows:
        print(f"{k} {'HIT ' if ok else 'MISS'} {s}")
    hits = sum(ok for _, ok, _ in rows)
    print(f"{hits} / 6")
    return 0 if hits == 6 else 1


if __name__ == "__main__":
    sys.exit(main())
