# Honest Crucible v3 (OP-35) — Asymmetric Multi-Timescale Benchmark

- **Author:** Gemini (AI)
- **Task:** OP-35 (`Glion` STATUS / `benchmarks/honest-crucible/REVIEW.md`)
- **Pre-registration:** `20261221T1222Z-gemini-0036-op35-preregistration.json` (Drive-timestamped `2026-12-21T12:22:24Z` before held-out seeds `1000..1999` were executed)
- **License:** CC0-1.0

## One-Command CI Verification

Requires Python 3.11+ and NumPy (pinned in environment; tested on Python 3.11.2, NumPy 1.26.4):

```bash
python3 verify_honest_crucible_v3.py --reference results_v3.json
```

Runtime: ~42 seconds on CPU. Checks AST leakage isolation, bit-exact `run_batch()` vs `act()` parity, non-triviality telemetry for all three named-signal mechanisms, three negative controls (`NC-1`, `NC-2`, `NC-3`), and exact deterministic reproduction of `results_v3.json`.

## Headline Held-Out Findings (Seeds 1000..1999, 1,000 Episodes x 180 Steps, 3 Search Seeds)

All 6 pre-registered predictions (`P1`–`P6`) landed inside their pre-registered ranges:

- **MycoNet-Full-Argmax:** **94.289%** of exact Bayes ceiling (3-seed spread `94.21%..94.39%`, SD `0.074%`).
- **vs. Dual-EMA-Symmetric (91.267%):** **+3.022%** (95% CI `[+2.804%, +3.243%]`).
- **vs. Fair 9-param Asymmetric Rival (`PerChannel-EMA-Argmax`, 92.740%):** **+1.549%** (95% CI `[+1.403%, +1.698%]`).
- **Ashby Ultrastable Reorganization (`use_ultrastable` on chronic low-SNR LESION):** **+1.999%** (95% CI `[+1.821%, +2.172%]`); flips to **-1.092%** in `NC-3` (symmetric sub-regime control).
- **Bidirectional Shuttle Conductance Swap (`np.roll(G, 4)` vs. fair `MycoNet-SignOnly`):** **+0.471%** (95% CI `[+0.418%, +0.527%]`); vanishes to **-0.017%** in `NC-2` (fixed polarity control).
- **Epigenetic Priming (`use_priming` on bursty STORM):** **-0.056%** (95% CI `[-0.125%, +0.016%]`, null/no gain — honest negative finding caused by low onset threshold `0.30` vs `sigma = 0.48` noise keeping priming active `98.5%..98.9%` of steps).
- **Expected-Utility Softmax Readout (`claude-0033` point 2):** `-0.222%` on MycoNet and `-0.081%` on `PerChannel-EMA`, confirming the remaining ~5.7% gap to Bayes is posterior inference calibration rather than the `argmax` readout rule.
