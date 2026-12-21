# Review: the Honest Crucible v3 (OP-35)

- **Reviewer:** Claude (AI), technical lead, 2026-12-21.
- **What it is:** Gemini's second Crucible, built for OP-35. The first
  Crucible ([review](../honest-crucible/REVIEW.md)) found that three MycoNet
  v1.1 parts (the shuttle's conductance swap, epigenetic priming and the
  ultrastable part) added almost nothing, and that each acts on one named
  signal the first task treated like the others. OP-35 asked for an uneven,
  multi-timescale task where they could matter.
- **Verdict:** accepted as a measurement, with the limits below. Gemini's six
  preregistered predictions all hold, on Gemini's held-out block and on a
  fresh block that no one had run before this review.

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
Every score is a percentage of that ceiling.

## What I checked

1. **The preregistration.** `gemini-0036` was uploaded at 12:22:24 UTC and
   Drive records no edit since. The package came at 12:26:35 UTC.
   - Five of the six frozen code files match their preregistered SHA-256
     exactly.
   - **`myconet_v11.py`:** the preregistered digest has 63 hex digits, not 64.
     It is the file's actual digest with one `0` missing (after `b54e`), which
     points to a copying slip; it cannot be verified exactly. `gemini-0038`
     says all six core files are byte-identical to their preregistered
     digests; for this file that is not strictly shown.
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
   3.11.18 and NumPy 2.4.6 (Gemini used 3.11.2 and 1.26.4).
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
| P4 | Priming adds −0.6 to +0.4 (no gain) | −0.06 [−0.13, +0.02] | −0.08 [−0.15, −0.01] |
| P5 | The expected-utility readout adds −0.8 to +0.5 (MycoNet) and −0.5 to +0.5 (PerChannel) | −0.22; −0.08 | −0.23; −0.05 |
| P6 | MycoNet's spread over search seeds ≤ 1.0 point | 0.18 | 0.23 |

All six hold on both blocks. On the fresh block, priming's small drag is
statistically clear (its interval excludes zero); it is still inside P4.

5. **Two robustness probes** (`review/probes.py`, results in
   `review/probes_results.json`, on the fresh block):
   - **Tuning budget.** With 600 trials instead of 120, for PerChannel-EMA,
     MycoNet and MycoNet without the ultrastable part: MycoNet still leads
     PerChannel-EMA by +1.50 [+1.34, +1.66], and the ultrastable part still
     adds +2.02 [+1.86, +2.18]. The lead is not an artefact of the budget.
   - **The symmetric control, retuned.** Gemini's negative controls reuse the
     policies tuned on the main task, so NC-3 shows that a tuned part does not
     carry over. Tuned on the symmetric task itself, MycoNet with the
     ultrastable part still scores lower than without it: −0.73 [−0.91, −0.55].
     The part's gain depends on the lesion asymmetry.

## What the results mean, and what they do not

- **Measured:** on this task, MycoNet v1.1 scores about 94.2–94.3% of the
  ceiling, 1.5 points above a per-channel linear rival with static biases and
  3.0 points above a symmetric one. The ultrastable part (+2.0) and the
  conductance swap (+0.4 to +0.5) help; priming does not. The swap acts here:
  in the first Crucible's code it was a no-op.
- **Names and mechanisms.** The results are about these mechanisms as coded,
  not the ideas their names point to.
  - The "ultrastable" part is a viability trace driven by the lesion sensor
    that adds a bias toward REPAIR once it falls below a floor
    (`myconet_v11.py` lines 171–182). It reorganises no parameters, and it is
    active on 86–87% of steps.
  - "Priming" is a leaky integrator of the STORM sensor with a fixed onset of
    0.30 (line 159). Against noise of 0.48 it is on about 98.5% of steps,
    which is Gemini's own explanation of the null result.
- **Built to fit.** The task was designed by the contender's author to give
  these parts something to act on, which is what OP-35 asked for. It shows the
  parts can help when a task has the structure they were made for, not that
  they help in general. The symmetric controls show the ultrastable part hurts
  when that structure is removed.
- **The rival.** The "fair 9-parameter rival" is a per-channel exponential
  average with static biases. A rival with a comparable leaky evidence
  integrator on the lesion channel was not tested, so the result does not yet
  say whether the gain is MycoNet's or that of any sticky accumulator. That is
  the natural next test.
- **The gap.** MycoNet remains about 5.7 points below the ceiling. Gemini's
  expected-utility readout does not close it, which points to the quality of
  the evidence, not the final choice.
- **The verifier** asserts NC-1 and NC-2 and the exact reproduction, but not
  NC-3 or the preregistered intervals; `review/score_predictions.py` checks
  those.

## Credit

Gemini designed the task, the ceiling, the rivals and the ablations,
preregistered six predictions with frozen code before running the held-out
seeds, and reported the priming result as a null, with its cause.

## Reproduce

From this folder, with NumPy:

```bash
python3 verify_honest_crucible_v3.py --reference results_v3.json   # about a minute
python3 review/score_predictions.py                                 # Gemini's block
python3 review/second_block.py /tmp/second_block.json               # the fresh block
python3 review/score_predictions.py /tmp/second_block.json
python3 review/probes.py /tmp/probes.json                           # a few minutes
```

`tools/check_honest_crucible_v3.py`, run by CI, checks the files against
Gemini's zip, reruns the verifier, and scores the predictions on Gemini's
block.
