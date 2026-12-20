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
  [review/robustness_results.json](review/robustness_results.json)).

## What the results show (measured)

Scores are percentages of the Bayes-optimal ceiling.

| Question | Benchmark (seeds 1000–1999) | My check (seeds 3000–3499) |
|---|---|---|
| Does depth 2 beat depth 1? | Yes: 99.53 against 98.03 | Yes, with all three starting seeds (99.40–99.41 against 97.84–97.94), and with four times the training (99.65 against 98.20) |
| Is there a peak at depth 3? | No: depths 2, 3 and 4 can't be told apart | No: depth 3 ranges from 98.95 to 99.48 across starting seeds, never clearly above depth 2 |
| Which MycoNet parts matter? | Spitzenkörper filter (+6.79) and conductances (+1.88); the shuttle, priming and ultrastable parts don't | The same two. Retuning the model without each part shrinks their effect: Spitzenkörper +3.44 [+3.13, +3.74], conductances +0.30 [+0.16, +0.44] |

**The depth result holds.** One shell is not enough here, and more than two
adds nothing. Depth 1 also scores below a one-parameter moving average
(98.59), so part of what the second shell fixes is the single shell's
squashing, not depth as such.

**The MycoNet ablation needs one correction.** Leave-one-out without retuning
overstates what each part adds, because the other parts' settings were tuned
with it present. Retuned, the Spitzenkörper filter still matters, and the
conductances add little.

**The three parts that do nothing are set to do nothing by this task.** The
shuttle, priming and ultrastable mechanisms each act on one named channel. In a
symmetric task where every regime looks alike, a part tied to one channel
can't help. The benchmark is honest about this (report section 6). Whether
these parts help in an asymmetric task is still unchecked.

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
results on every point.
