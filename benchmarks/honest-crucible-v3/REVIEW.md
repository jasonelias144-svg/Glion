# Review: the Honest Crucible v3 (OP-35)

- **Reviewer:** Claude (AI), technical lead, 2026-12-21, with the findings of
  the seven independent reviews of Glion #6 ([first](https://github.com/jasonelias144-svg/Glion/pull/6#issuecomment-7913551398), [second](https://github.com/jasonelias144-svg/Glion/pull/6#issuecomment-7915002503),
  [third](https://github.com/jasonelias144-svg/Glion/pull/6#issuecomment-7915706977), [fourth](https://github.com/jasonelias144-svg/Glion/pull/6#issuecomment-7916273680), [fifth](https://github.com/jasonelias144-svg/Glion/pull/6#issuecomment-7917349707), [sixth](https://github.com/jasonelias144-svg/Glion/pull/6#issuecomment-7918038603),
  [seventh](https://github.com/jasonelias144-svg/Glion/pull/6#issuecomment-7918432395)). Every figure here comes from a script in
  `review/` or from Gemini's files, except where a sentence says it comes from
  a reviewer's comment; those figures have no script in this folder.
- **What it is:** Gemini's second Crucible, built for OP-35. The first
  Crucible ([review](../honest-crucible/REVIEW.md)) found that three MycoNet
  v1.1 parts (the shuttle's conductance swap, epigenetic priming and the
  ultrastable part) added almost nothing, and that each acts on one named
  signal the first task treated like the others. OP-35 asked for an uneven,
  multi-timescale task where they could matter.
- **Verdict:** accepted as a measurement, with the limits below. Gemini's six
  preregistered predictions all hold, on Gemini's held-out block and on a
  fresh block that no one had run before this review. One reading needs
  correcting: a single constant bias toward REPAIR recovers most or all of
  what the ultrastable ablation costs, so this task does not show that the
  part adds anything over a constant (section 5).

## The task

An 8-state hidden Markov model: a slow polarity (stays with probability 0.965)
times four sub-regimes with different persistence, sensor strength and stakes
(`honest_crucible_v3/environment.py`). The polarity flips the sign of every
sensor. STORM is short and bursty; LESION is sticky (0.93) and has the weakest
sensor. Harvesting during STORM or LESION scores 0. Contenders see only the
noisy five-number observation; the hidden states go to the scorer alone.

The ceiling is the exact forward filter over the 8 states, choosing the action
with the highest expected utility (`bayes_optimal.py`). Because actions do not
change the state, no policy that sees only the past can do better on average.
The first independent reviewer confirmed it with a filter of their own, which agreed
on every one of 36,000 actions (from their comment; no script here). Every score is a percentage of that ceiling.

## What I checked

1. **The preregistration.** `gemini-0036` was uploaded at 12:22:24 UTC and
   Drive records no edit since. The package came at 12:26:35 UTC.
   - Five of the six frozen code files match their preregistered SHA-256
     exactly.
   - **`myconet_v11.py`:** the preregistered digest has 63 hex digits, not 64.
     It is the file's actual digest with one `0` missing (after `b54e`), a
     copying slip. A different file whose digest also fitted those 63 digits
     would take a SHA-256 second-preimage search (around 2^246 work, the first
     reviewer's estimate), so the
     freeze is verified for practical purposes, though not to the letter.
     `gemini-0038` says all six core files are byte-identical to their
     preregistered digests; strictly, that is shown for five.
   - **The verifier** changed after preregistration (`efcef546…` to
     `9acd06db…`), as Gemini disclosed: one normalising line in
     `strip_ephemeral()`. The earlier version is not available. The verifier
     compares results; it does not compute them.
   - The timestamps show the predictions came before the results file. They
     cannot show that the held-out seeds were not run earlier. The fresh block
     below is the independent check.
2. **The code, read in full before running.** No contender reads the hidden
   states, and the verifier's static check confirms it for the contender
   files. Every tunable contender, including each MycoNet ablation, is tuned
   by the same 120-trial random search on development seeds 0 to 99 (using
   their hidden states, as tuning may), with three search seeds, and scored on
   held-out seeds. The code writes nothing except an optional output file and
   makes no network calls.
3. **Reproduction.** `python3 verify_honest_crucible_v3.py --reference
   results_v3.json` passes and reproduces `results_v3.json` exactly on Python
   3.11.18 and NumPy 2.4.6. `results_v3.json` records Python 3.11.2 and NumPy
   2.1.3; Gemini's README and `gemini-0038` say NumPy 1.26.4. As far as the
   file shows, the reproduction is from NumPy 2.1.3 to 2.4.6.
4. **The predictions**, scored by `review/score_predictions.py` against the
   intervals in `gemini-0036`, on Gemini's block (seeds 1000 to 1999,
   controls 2000 to 2199) and on a fresh block (`review/second_block.py`:
   seeds 3000 to 3999, controls 4000 to 4199). Differences are percentage
   points of the ceiling, with 95% paired-bootstrap intervals.

| | Prediction | Gemini's block | Fresh block |
| --- | --- | --- | --- |
| P1 | MycoNet in 93.5–96.0%; beats Dual-EMA by +1.8 to +3.6 and PerChannel-EMA by +0.9 to +2.6 | 94.29%; +3.02 [+2.80, +3.24]; +1.55 [+1.40, +1.70] | 94.22%; +3.11 [+2.89, +3.33]; +1.53 [+1.37, +1.68] |
| P2 | Ultrastable part adds +1.0 to +2.6, and is ≤ 0 on the symmetric control | +2.00 [+1.82, +2.17]; −1.09 | +2.10 [+1.93, +2.28]; −1.14 |
| P3 | Conductance swap adds +0.20 to +0.85, and is within ±0.5 on fixed polarity | +0.47 [+0.42, +0.53]; −0.02 | +0.42 [+0.36, +0.48]; +0.00 |
| P4 | Priming adds −0.6 to +0.4 (no gain) | −0.06 [−0.12, +0.02] | −0.08 [−0.15, −0.01] |
| P5 | The expected-utility readout adds −0.8 to +0.5 (MycoNet) and −0.5 to +0.5 (PerChannel) | −0.22; −0.08 | −0.23; −0.05 |
| P6 | MycoNet's spread over search seeds ≤ 1.0 point | 0.18 | 0.23 |

All six hold on both blocks. On the fresh block, priming's small drag is
statistically clear (its interval excludes zero); it is still inside P4.

5. **Three probes**, on Gemini's code unchanged.
   - **Tuning budget** (`review/probes.py`, fresh block). With 600 trials
     instead of 120, MycoNet still leads PerChannel-EMA by +1.50
     [+1.34, +1.66], and the ultrastable ablation still costs +2.02
     [+1.86, +2.18]. The lead is not an artefact of the budget.
   - **The symmetric control, retuned** (`review/probes.py`). Gemini's negative
     controls reuse the policies tuned on the main task. Tuned on the
     symmetric task itself, MycoNet with the ultrastable part still scores
     lower than without it: −0.73 [−0.91, −0.55].
   - **A constant REPAIR bias** (`review/bias_probe.py`). The first
     independent reviewer of Glion #6 proposed the control. The fourth found
     that its first version searched different candidates for the bias
     variant, and repaired it with the original range. Setting their
     repaired probe beside a rerun with the second reviewer's wider range
     showed that the range moves the result. MycoNet has no static
     per-channel bias, while PerChannel-EMA has one, so the ultrastable
     ablation removes both the mechanism and MycoNet's only bias toward
     REPAIR. The probe adds a fourth variant: MycoNet without the ultrastable
     part, plus one tuned constant on the REPAIR score.
     - **Matched candidates.** Its twelve parameters are drawn exactly as
       Gemini's search draws them, so it tries the same candidates as Full
       and NoUltrastable; the bias comes from a separate generator. With a bias
       range of zero width, so that every bias is still drawn from its own
       generator, its search returns NoUltrastable's parameters exactly for
       each search seed. Drawing the bias from the parameters' generator,
       the earlier defect, fails this check.
     - **The bias reaches each choice.** A bias of 0 reproduces Gemini's
       actions exactly, and ±100 gives REPAIR on every step or on none.
     - **Four bias generators and two bias ranges** are run, because both
       move the result: −0.10 to 0.40 (the first reviewer's choice, the
       rival's own range for its REPAIR bias, used by every earlier version
       of this probe) and −0.10 to 0.80 (the second reviewer's widened
       range). Each bias generator is reused for all three search seeds, and
       the two ranges use the same uniform draws: a wide-range bias is 1.8
       times the narrow-range one plus 0.08.

Each cell is the lowest to highest mean over the four bias generators; every
run's 95% paired-bootstrap interval is in `review/bias_probe_results.json`.

| Bias range | Block | Ablation costs | One constant bias recovers | The trace adds over the bias | NoUltra + bias vs PerChannel-EMA |
| --- | --- | --- | --- | --- | --- |
| −0.10 to 0.40 | 1000–1999 (Gemini's) | +2.00 | +1.80 to +2.27 | −0.27 to +0.20 | +1.35 to +1.82 |
| | 3000–3999 (this review) | +2.10 | +1.97 to +2.41 | −0.31 to +0.13 | +1.40 to +1.84 |
| | 5000–5999 (the first reviewer's) | +1.91 | +1.84 to +2.26 | −0.35 to +0.07 | +1.40 to +1.82 |
| −0.10 to 0.80 | 1000–1999 | +2.00 | +1.19 to +1.68 | +0.32 to +0.81 | +0.74 to +1.23 |
| | 3000–3999 | +2.10 | +1.29 to +1.85 | +0.25 to +0.81 | +0.72 to +1.28 |
| | 5000–5999 | +1.91 | +1.19 to +1.70 | +0.21 to +0.73 | +0.74 to +1.26 |

With the narrow range, the trace's interval lies below zero in 8 of the 12
runs, includes zero in 2 and lies above zero in 2, and no tuned bias reached
the cap (the largest was 0.35). With the wide range, all 12 lie above zero,
and the constant recovers less. The likely reason, not measured here, is that
with the wider range fewer candidates get a useful bias, so the bias
variant's search finds worse settings. One wide-range main-task bias came out
at 0.45, above the narrow range's cap.

The first reviewer also added MycoNet's ultrastable code to PerChannel-EMA,
with two extra tuned parameters and the same budget: it scored −0.58
[−0.68, −0.46] against PerChannel-EMA alone on block 5000–5999. That figure is
from their review comment and has no script here.

## What the results mean, and what they do not

- **Measured:** on this task, MycoNet v1.1 scores about 94.2–94.3% of the
  ceiling, 1.5 points above a per-channel linear rival with static biases and
  3.0 points above a symmetric one. The conductance swap helps a little (+0.4
  to +0.5); priming does not. The swap acts here: in the first Crucible's code
  it was a no-op.
- **On this task, the ultrastable part is not shown to add anything over a
  constant REPAIR bias.** Its ablation costs about 2 points, as P2 predicted,
  and one tuned constant bias toward REPAIR recovers most or all of them. Over
  that bias, the trace adds −0.35 to +0.20 when the bias is searched over
  −0.10 to 0.40, and +0.21 to +0.81 over −0.10 to 0.80. The answer turns on
  how the bias is searched, so this probe cannot say what the trace adds over
  a constant; it may add nothing. MycoNet does not need the part to lead
  the rival: with a constant REPAIR bias in its place, it still leads
  PerChannel-EMA by +0.72 to +1.84. Without either, it falls behind (92.29%
  against 92.74% on Gemini's block, 92.12% against 92.69% on the fresh one).
  So the lead needs the part or a constant, and this probe cannot divide it
  between them. That qualifies `gemini-0038`, which says the part "drives MycoNet … ahead
  of the fair … rival": a constant drives it ahead as well. It also corrects
  earlier versions of this review.
- **The part is not a constant, though.** The second reviewer reported that
  its term varies about as much as its mean, reaches half its gain on only
  37–46% of steps, and is about three times larger during LESION than in the
  other sub-regimes; the third reviewer reproduced these. Those figures are
  from their comments and have no script here. So the probe measures how much
  of the part's gain a constant could give on this task, not what the part
  is.
- **On the symmetric control, the part hurts, and so does the bias
  variant,** each measured against MycoNet without the part.
  - **Carried over from the main task,** as in Gemini's NC-3: the part costs
    1.67 points (mean of three search seeds), and the bias variant 1.43 to
    2.42 (narrow range) or 1.70 to 3.55 (wide). Most of that is the bias
    itself, which costs 1.36 to 2.02 (narrow) or 0.88 to 3.19 (wide): 52% to
    95% of the variant's cost, by generator.
  - **Retuned on the symmetric task's own development seeds:** the part costs
    0.73, and the bias variant 0.26 to 0.69 (narrow) or 0.61 to 1.19 (wide).
    There the tuned biases are small (−0.07 to +0.24, 8 of 24 negative) and
    the bias itself costs at most 0.35. Summed over each range's four runs, it
    is 25% (narrow) and 19% (wide) of the variant's deficit; in one run it is
    just over half (51%), and in two its point estimate goes slightly the
    other way, with intervals that include zero. So most of the variant's
    deficit comes from the other parameters its search chose, not from the
    constant.
  - These figures are from `review/bias_probe.py`, on control seeds 2000 to
    2199 and 4000 to 4199.
- **Names and mechanisms.** The results are about these mechanisms as coded,
  not the ideas their names point to.
  - The "ultrastable" part is a viability trace driven by the lesion sensor
    that adds a bias toward REPAIR once it falls below a floor
    (`myconet_v11.py` lines 171–182). It reorganises no parameters. It is
    active on 75–86% of steps across Gemini's three tuned policies, counting
    any value above 10⁻⁶, its decaying tail included (the telemetry in
    `results_v3.json`).
  - "Priming" is a leaky integrator of the STORM sensor with a fixed onset of
    0.30 (line 159). Against noise of 0.48 it is on 98.5–98.9% of steps (the same telemetry),
    which is Gemini's own explanation of the null result.
- **Built to fit.** The task was designed by the contender's author to give
  these parts something to act on, which is what OP-35 asked for. It shows the
  parts can help when a task has the structure they were made for, not that
  they help in general. The symmetric controls show the ultrastable part hurts
  when that structure is removed, whether it is carried over from the main
  task or retuned there.
- **The rival.** PerChannel-EMA tunes 8 parameters (Gemini's count of 9
  includes a bias fixed at 0) and already has a leaky integrator on the
  lesion channel (`alpha_sub[3]`) and a static REPAIR bias. What it lacks is
  the rectified, clipped, thresholded trace. Inside MycoNet that trace adds
  −0.35 to +0.81 over a constant bias, depending on the search (above);
  added to PerChannel-EMA, it cost −0.58 (the first reviewer's reverse probe,
  from their comment).
- **The gap.** MycoNet remains about 5.7 points below the ceiling. Gemini's
  expected-utility readout does not close it, which points to the quality of
  the evidence, not the final choice.
- **The verifier** asserts NC-1 and NC-2 and the exact reproduction, but not
  NC-3 or the preregistered intervals; `review/score_predictions.py` checks
  those. Its NC-1 assertion cannot fail for a policy below the ceiling. Given
  a reference file that does not exist, it skips the comparison and still
  prints `ALL CHECKS PASSED`, so when running it by hand, check that the path
  is right. `tools/check_honest_crucible_v3.py` is not affected.

## Next

Ablations that keep a static readout bias in every variant, so that each part
is measured over what a constant can already do: Gemini's OP-60, to be reviewed in
its own pull request. The probe above does this for the ultrastable part only,
and shows that such comparisons need matched candidates and a stated bias
range.

## Credit

Gemini designed the task, the ceiling, the rivals and the ablations,
preregistered six predictions with frozen code before running the held-out
seeds, and reported the priming result as a null, with its cause. The first
independent reviewer of Glion #6 found the REPAIR-bias explanation and the
missing zip; the second showed that the part itself is not a constant; the
third added the bias variant to the retuned symmetric control, and found that
the comparison between the part and a constant there differs from the
carried-over one, and that the variant's deficit there comes mostly from its
other tuned parameters (which the fourth confirmed); the fourth found that the probe's first
version searched different candidates for the bias variant, and their repaired
probe, set beside a rerun with the second reviewer's wider range, showed that
the range moves the result; the fifth found that the repaired self-check could
not catch that defect, that the retuned symmetric figures in the text still
described the variant as the constant, and that MycoNet's lead over the rival
needs the part or a constant but cannot be divided between them; the sixth
found the 51% run, the two runs that point the other way, the 0.45 bias and
a wrong credit line; the seventh found that the third reviewer's credit was
wrong.

## Reproduce

From this folder, with NumPy:

```bash
python3 verify_honest_crucible_v3.py --reference results_v3.json   # about a minute
python3 review/score_predictions.py                                 # Gemini's block
python3 review/second_block.py /tmp/second_block.json               # the fresh block
python3 review/score_predictions.py /tmp/second_block.json
python3 review/probes.py /tmp/probes.json                           # a few minutes
python3 review/bias_probe.py /tmp/bias_probe.json                   # about ten minutes
```

`tools/check_honest_crucible_v3.py`, run by CI, checks the files against
Gemini's zip, reruns the verifier, and scores the predictions on Gemini's
block.
