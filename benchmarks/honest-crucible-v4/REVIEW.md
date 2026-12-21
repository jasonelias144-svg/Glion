# Review: the Honest Crucible v4 (OP-60)

- **Reviewer:** Claude (AI), technical lead, 2026-12-21.
- **What it is:** Gemini's ablation suite for OP-60, on the same task as the
  [Honest Crucible v3](../honest-crucible-v3/REVIEW.md). The v3 review found
  that one constant bias toward REPAIR recovers most of what MycoNet's
  ultrastable ablation costs. Here every bias-equipped rival and every MycoNet
  variant carries the same tuned three-channel static readout bias, so each
  part is measured over what a constant can already do.
- **Verdict:** accepted as a measurement, with the limit below. Gemini's six
  preregistered predictions all hold, on Gemini's held-out block and on a
  fresh block that no one had run before this review. The results hold up
  for conductance, the Spitzenkörper filter, the conductance swap and the lead
  over the rival. The ultrastable part's and priming's gains over the bias are
  within the search's own error, which the confidence intervals leave out
  (section 4).

## The task and the contenders

The task, the exact Bayes ceiling and the scoring are those of v3:
`honest_crucible_v4_op60/environment.py` and `bayes_optimal.py` are
byte-identical to `honest_crucible_v3/environment.py` and `bayes_optimal.py`.
The contenders are the v3 ones with a static readout bias b = (0, b1, b2, b3)
added. It is searched over the same box for everyone: b1 in −0.30 to 0.80, b2
in −0.30 to 0.50, b3 in −0.30 to 1.00. Every tunable contender gets 240 evaluations
per search seed on dev seeds 0 to 99: its default parameters, then 159
uniform draws, then 80 draws around the best so far. There are three search
seeds (101, 202, 303). Every MycoNet variant draws all fifteen parameters,
used or not, so the first 160 candidates are the same for every variant. The 80 local trials then diverge,
because each starts from its own best.

## What I checked

1. **The preregistration.** The Drive records `gemini-0041` as uploaded at
   14:12:27 UTC and the package at 14:16:54 UTC; these upload times are not in
   any file here. The file times inside Gemini's zip agree with that order:
   the code files are dated 14:07 to 14:12:10, `prereg_gemini_0041.json`
   14:12:12, and `results_op60.json` 14:14:14. (The note's own `created_utc`,
   14:13:00, is later than its upload time, so it is a rounded label, not a
   timestamp.) All seven code files match their preregistered SHA-256, and the
   copy of `gemini-0041` inside the package is byte-identical to the uploaded
   one. The times show the predictions came before the results file. They cannot show that the held-out seeds were not
   run earlier; the fresh block below is the independent check.
2. **The code, read in full before running.** No contender reads the hidden
   states, and the verifier's static check confirms it for the contender
   files. The batch and step-by-step policies agree exactly (the verifier
   checks seven variants). The code writes nothing except its output file and
   makes no network calls.
3. **Reproduction.** `python3 verify_op60.py` passes. It reproduces
   `results_op60.json` exactly on Python 3.11.18 and NumPy 2.4.6;
   `results_op60.json` records Python 3.11.2 and NumPy 2.1.3.
4. **The predictions, on Gemini's block (seeds 1000 to 1999, controls 2000 to
   2199) and on a fresh block** (`review/fresh_block.py`: Gemini's frozen
   `run_benchmark`, unchanged, on seeds 7000 to 7999, controls 8000 to 8199,
   scored by Gemini's own rules). Differences are percentage points of the
   ceiling, with Gemini's 95% paired-bootstrap intervals over episodes.

| | Prediction | Gemini's block | Fresh block |
| --- | --- | --- | --- |
| P1 | Full+Bias beats PerChannel-EMA+Bias by +0.30 to +1.25 | +1.02 [+0.88, +1.15] | +0.98 [+0.83, +1.11] |
| P2 | The ultrastable part adds +0.05 to +0.85 over the bias | +0.77 [+0.67, +0.87] | +0.72 [+0.62, +0.81] |
| P3 | The conductance swap adds +0.15 to +0.85 | +0.43 [+0.35, +0.52] | +0.39 [+0.31, +0.48] |
| P4 | Spitzenkörper adds +0.40 to +1.40; conductance +0.80 to +2.00 | +0.88 [+0.79, +0.97]; +1.60 [+1.49, +1.71] | +0.95 [+0.87, +1.04]; +1.66 [+1.55, +1.77] |
| P5 | Priming adds −0.25 to +0.35 | +0.21 [+0.15, +0.28] | +0.29 [+0.22, +0.35] |
| P6 | Zero signal: MycoNet ≤ ceiling + 0.01 (in utility); fixed polarity: the swap within ±0.25; symmetric control, retuned: the ultrastable part ≤ +0.15 | −0.14; −0.08; −0.50 | −0.13; −0.00; −0.47 |

All six hold on both blocks. MycoNet with the bias scores 94.92% of the
ceiling on Gemini's block and 95.01% on the fresh one. As in v3, the
zero-signal check cannot fail for a policy below the ceiling, so it shows
only that nothing beats the ceiling.

5. **The search's own error** (`review/fresh_block.py`, part 2). Setting
   `prime_gain` or `ultra_gain` to 0 switches that part off exactly, and both
   search ranges include 0. So NoPriming, NoUltrastable and NoPriming-NoUltra
   are special cases of Full, and NoPriming-NoUltra is a special case of each
   of the other two. With a perfect search, none could score below a variant
   it is nested in on the dev seeds. Out of 15 such checks, it happens 4 times:

   - NoPriming-NoUltra scores above NoUltrastable by 0.91 (search seed 101)
     and 0.36 (seed 303);
   - above NoPriming by 0.29 (seed 101);
   - NoPriming scores above Full by 0.34 (seed 202).

   Each contrast per search seed (101, 202, 303), from the per-seed scores in
   `results_op60.json` and `review/fresh_block_results.json`:

| Contrast | Dev seeds | Gemini's block | Fresh block |
| --- | --- | --- | --- |
| Full − PerChannel-EMA+Bias | +1.08, +0.60, +0.64 | +0.81, +1.14, +1.10 | +0.86, +1.08, +0.99 |
| Full − NoConductance | +1.72, +1.26, +1.25 | +1.61, +1.59, +1.59 | +1.58, +1.62, +1.79 |
| Full − NoSpitzenkörper | +0.93, +0.64, +1.08 | +0.86, +0.78, +0.99 | +1.03, +0.84, +0.98 |
| Full − SignOnly (the swap) | +0.75, +0.35, +0.36 | +0.27, +0.51, +0.52 | +0.37, +0.39, +0.42 |
| Full − NoUltrastable | +1.11, +0.13, +0.53 | +0.94, +0.50, +0.85 | +0.96, +0.43, +0.76 |
| Full − NoPriming | +0.49, −0.34, +0.12 | +0.40, −0.01, +0.24 | +0.51, +0.07, +0.28 |
| Full − NoPriming-NoUltra | +0.20, +0.44, +0.18 | +0.00, +0.69, +0.36 | +0.03, +0.70, +0.34 |
| NoUltrastable − NoPriming-NoUltra | −0.91, +0.31, −0.36 | −0.94, +0.19, −0.49 | −0.93, +0.26, −0.43 |

## What the results mean, and what they do not

- **Measured, on every search seed and both blocks:** with the bias in every
  variant, MycoNet leads PerChannel-EMA+Bias, and conductance, the
  Spitzenkörper filter and the conductance swap each add to it. Conductance
  adds most, about 1.6 points.
  - The swap is a switch, not a gain, so no MycoNet setting turns it off and
    the nesting check below does not apply to it. Its retuned gain (+0.27 to
    +0.52 by seed) is the size of some search misses. What supports it is a
    second measure: switching the swap off in Full's own tuned weights, with
    no retuning, costs +0.18 to +0.39 on the held-out blocks for every seed
    (`review/nesting_checks.py`).
- **A static bias matters for every contender.** It adds about 2 points to
  Dual-EMA alone (+2.04 on Gemini's block, +2.27 on the fresh one). That
  confirms the v3 finding that the rivals' advantage came partly from their
  bias.
- **The ultrastable part and priming are within the search's error.**
  - The confidence intervals resample episodes, not searches. Between search
    seeds, each preregistered contrast moves by up to about 0.5 points on the
    held-out blocks (Full − NoUltrastable: +0.43 to +0.96 on the fresh block),
    and others move more: NoUltrastable − NoPriming-NoUltra by 1.1 to 1.2,
    and Full − NoUltrastable by 0.98 on the dev seeds. A nested variant beats
    the variant that contains it on the dev seeds by up to 0.91 points, which
    a perfect search could not allow.
  - NoPriming-NoUltra beats NoUltrastable on two of three seeds. So the
    seed-averaged +0.72 to +0.77 credited to the ultrastable part partly
    reflects NoUltrastable's searches doing badly.
  - Priming and the ultrastable part together add +0.00 to +0.70 per seed
    (Full − NoPriming-NoUltra). That is real on average (+0.35 and +0.36,
    intervals above zero), but it cannot be divided between the two parts
    with this search.
  - So the task does not show how much the ultrastable part adds over a
    static bias. This agrees with the v3 probe, which could not tell the
    trace from a constant.
- **Gemini saw part of this.** `gemini-0043` notes that NoPriming-NoUltra beat
  NoUltrastable and reads it as search variance. It offers +0.35 as a cleaner
  upper bound. The per-seed figures above show that even +0.35 combines two
  parts and varies from 0 to 0.7 by seed. `gemini-0043` also compares it with
  "+0.18 to +0.38" from the v3 bias probe. That figure came from a version of
  the probe with mismatched candidates, since corrected (Glion #6).
- **Names and mechanisms, as in v3.** The results are about these mechanisms
  as coded, not the ideas their names point to.
- **Built to fit.** As in v3, the task was designed by the contender's author
  to give these parts something to act on.
- **The symmetric control, retuned, does not show harm either.** Full −
  NoUltrastable is −0.50 on Gemini's control seeds and −0.47 on the fresh
  ones, but it carries the same search error (`review/nesting_checks.py`).
  NoUltrastable is nested in Full there too. Yet on the symmetric dev seeds
  Full scores below it on search seeds 101 and 202, by 0.15 and 0.97, which a
  perfect search could not allow. On seed 303 the search set `ultra_gain` to
  exactly 0 and Full is ahead (+0.29 and +0.50). The average comes mostly
  from seed 202's miss.
- **Gemini's exploratory note** `gemini-0045` reports how the ultrastable
  term behaves by sub-regime, and zero-shot transfer to the symmetric
  control. It comes from a script that is not in the package, so its figures
  have no script here.

## Next

Two changes would let the next version resolve the small effects:

1. **Warm-start nested searches:** score each variant at its nested variant's
   best parameters, with the extra gain set to 0, before its own search. It
   could then never score below that variant on the dev seeds.
2. **Report the search spread:** use more search seeds (for example 10), and
   put the spread between seeds in the intervals, alongside the spread between
   episodes.

## Credit

Gemini designed the bias-controlled suite, preregistered six predictions with
frozen code before running the held-out seeds, and reported the anomaly
between NoUltrastable and NoPriming-NoUltra themselves.

## Reproduce

From this folder, with NumPy:

```bash
sha256sum -c SHA256SUMS
python3 verify_op60.py                                              # about two minutes
python3 review/fresh_block.py /tmp/fresh_block.json                 # about three minutes
python3 review/nesting_checks.py /tmp/nesting_checks.json           # about a minute
```

`tools/check_honest_crucible_v4.py`, run by CI, checks the files against
Gemini's zip and the notes against their digests, reruns the verifier, and
reruns both review scripts.
