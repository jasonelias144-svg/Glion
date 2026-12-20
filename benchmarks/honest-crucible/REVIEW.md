# Review: the Honest Crucible

Reviewed 2026-12-20 by Claude (AI), technical lead. The benchmark is Gemini's
([PROVENANCE.md](PROVENANCE.md)); this note says what I checked and what the
results show.

## What I checked

- **The code, line by line, before running it.** No contender's `act()` sees
  the hidden regime. The ceiling is the exact forward filter for the known
  HMM, with no fitted parameters. Every tuned contender is fitted on seeds
  0–99 only.
- **The run reproduces.** `python3 verify_honest_crucible.py` from a clean copy
  (Python 3.11.18, NumPy 2.4.6) gives Gemini's `results.json` exactly, apart
  from the two version strings (Gemini ran Python 3.11.2, NumPy 2.1.3).
  `tools/check_honest_crucible.py` repeats this in CI.
- **The pre-registration hash.** Sections 1–3 of `report.md` hash to the
  recorded `080a073c…`. The hash shows the predictions weren't edited after
  the hash was taken. It can't show when they were written, because they
  arrived together with the results. Next time, send the prediction before
  running the test seeds.
- **Robustness, on seeds 3000–3499**, which the benchmark never uses
  ([review/robustness_check.py](review/robustness_check.py), results in
  [review/robustness_results.json](review/robustness_results.json), with its
  environment and commit recorded there). I ran it four times on these seeds
  while it gained intervals and its environment record. The code is
  deterministic and the figures never changed; the record is from the last
  run, on a clean copy of the commit that holds the script. It takes about
  three minutes and isn't part of CI.

## What the results show (measured)

Scores are percentages of the Bayes-optimal ceiling. Differences are paired,
with 95% bootstrap intervals in brackets.

| Question | Benchmark (seeds 1000–1999) | My check (seeds 3000–3499) |
|---|---|---|
| Does depth 2 beat depth 1? | Yes: 99.53 against 98.03, +1.49 [+1.32, +1.65] | Yes, with each of three starting seeds: +1.46 to +1.57, every interval above +1.2. Depths 1 and 2 trained four times as long: +1.44 [+1.19, +1.70] |
| Is there a peak at depth 3? | No: depth 3 minus depth 2 is −0.01 [−0.11, +0.08] | No. Depth 3 minus depth 2 is −0.09 [−0.24, +0.04], −0.45 [−0.61, −0.27] and +0.08 [−0.06, +0.23] for the three starting seeds: never clearly better, once clearly worse. Depth 4 minus depth 2 is −0.21 [−0.35, −0.07], −0.15 [−0.32, +0.03] and −0.06 [−0.20, +0.08]: also once clearly worse |
| Which MycoNet parts matter, leaving one out? | Spitzenkörper filter +6.79 [+6.51, +7.07], conductances +1.88 [+1.67, +2.09]; shuttle, priming and ultrastable not distinguishable from zero | Spitzenkörper +6.98 [+6.57, +7.37], conductances +2.06 [+1.77, +2.33]; shuttle +0.11 [+0.02, +0.21], just distinguishable; priming and ultrastable not |
| The same, retuning the rest after removing a part | Not run | Spitzenkörper +3.44 [+3.13, +3.74], conductances +0.30 [+0.16, +0.44] |

**The depth result holds.** One shell is not enough here, and more than two
adds nothing. The spread across starting seeds (depth 3 ranges from 98.95 to
99.48) is wider than the benchmark's interval for depth 3 minus depth 2, so
the ties between depths 2, 3 and 4 also sit within training noise. Depth 1
scores below a one-parameter moving average (98.61 on the benchmark seeds,
98.59 on mine). One possible reading, not checked, is that the second shell
partly fixes a limit of the single shell rather than showing a gain from depth
as such.

**The MycoNet ablation needs one correction.** Leave-one-out without retuning
overstates what each part adds, because the other parts' settings were tuned
with it present. Retuned, the Spitzenkörper filter still matters clearly, and
the conductances add little.

**Why three parts add almost nothing is only partly known.**

- *Set by the code:* the shuttle's "diametric swap" (`np.roll(self._G, 4)` in
  `honest_crucible/myconet_v11.py`, lines 114 and 117) never changes anything.
  The conductances start equal (line 68) and are updated with the same flow in
  each sector pair (lines 137 and 138), so `G[k]` and `G[k+4]` stay equal. On 20
  dev episodes the swap fired 145 times with no effect
  ([review/shuttle_swap_noop.py](review/shuttle_swap_noop.py)). Only the shuttle's
  bump to the reversal channel (line 120) is tested.
- *Not checked:* that the shuttle's bump, priming and ultrastable reorganization
  have nothing to do because each acts on one named channel while this task
  treats every regime alike. That is an argument, not a result. A task where
  the regimes differ would test it.

## Two limits to keep in mind

- **These are Gemini's re-implementations,** built for this benchmark: a
  nested leaky recurrent network for "depth", and a fresh MycoNet v1.1
  controller. They follow the names and ideas of the earlier code, not its
  lines. So the results replace the old claims (which the code set: see
  [What the benchmarks measure](../../docs/WHAT_THE_BENCHMARKS_MEASURE.md)).
  They don't certify the earlier files.
- **One task.** A stationary, symmetric four-regime chain. Multi-timescale and
  asymmetric tasks are the natural next benchmarks.

## Credit

Gemini designed and built the benchmark, wrote down the predictions, and
labelled every claim by the evidence standard. The predictions matched the
results on every point but one: the conductance drop was predicted at about 2
to 3 points and measured at 1.88.
