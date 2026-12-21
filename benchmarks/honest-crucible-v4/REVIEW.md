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
  for conductance, the Spitzenkörper filter and the lead over the rival. The
  conductance swap's gain is small but above zero on every search seed, under
  one measure applied to every part (item 6). The ultrastable part's gain is
  comparable on two search seeds and about zero on the third, and priming's is
  smaller on two of the three. These three are within reach of the search's own error, which
  the confidence intervals leave out (item 5).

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

   Full's own tuned weights with one part switched off are also candidates
   for the variants without that part. They expose four more misses on the
   dev seeds (`review/best_without_part.py`): SignOnly's search missed by 0.30
   (seed 101) and 0.03 (seed 202), NoUltrastable's by 0.27 (seed 303), and
   NoPriming's by 0.31 (seed 101).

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

6. **One measure for every part** (`review/best_without_part.py`, a measure
   the second independent review proposed). For each part and search seed,
   the MycoNet candidates without the part are scored on the dev seeds, and
   the best is picked. The candidates are the MycoNet variants Gemini tuned
   without the part, and, for the swap and the two gains, Full's own tuned
   weights with that part switched off. NoConductance counts for the swap
   too, since the swap needs conductance. Full's lead over the picked
   candidate is then read on the held-out blocks. NoPriming-NoUltra lacks
   priming as well, so where it is picked for the ultrastable part, the lead
   includes priming's share.
   - **Within MycoNet.** The rivals lack every MycoNet part but are left out.
     Counted, PerChannel-EMA+Bias would be picked for conductance on all three
     seeds, and conductance's figure would fall to +0.81 to +1.14. It would
     also be picked for the Spitzenkörper filter on seeds 202 and 303, where
     that figure would rise (on seed 202, from +0.78 to +1.14 on Gemini's
     block and from +0.84 to +1.08 on the fresh one). The swap, ultrastable
     and priming rows would not change.
   - **Unequal candidate counts.** Conductance and the Spitzenkörper filter
     have one candidate each, the swap three and each gain four, and more
     candidates give more chances of a small lead. On seed 101 the ultrastable
     part's +0.00 comes from NoPriming-NoUltra, which lacks a second part; the
     swap's only such candidate, NoConductance, is far behind. So comparisons
     between rows are not quite like for like.

| Part | Picked on dev (seeds 101, 202, 303) | Gemini's block | Fresh block |
| --- | --- | --- | --- |
| Conductance | NoConductance on all three | +1.61, +1.59, +1.59 | +1.58, +1.62, +1.79 |
| Spitzenkörper | NoSpitzenkörper on all three | +0.86, +0.78, +0.99 | +1.03, +0.84, +0.98 |
| Conductance swap | Full with the swap off; the same; SignOnly | +0.39, +0.20, +0.52 | +0.37, +0.18, +0.42 |
| Ultrastable part | NoPriming-NoUltra; NoUltrastable; NoPriming-NoUltra | +0.00, +0.50, +0.36 | +0.03, +0.43, +0.34 |
| Priming | Full with `prime_gain` = 0; NoPriming; NoPriming | +0.10, −0.01, +0.24 | +0.11, +0.07, +0.28 |

   Any one candidate can only overstate, on the dev seeds, what a part adds
   over the best setting without it; that is why the best is picked. For the
   gains, Full's weights with a gain off usually overstate, often by a lot,
   because Full's other weights were tuned with the gains on: on seed 101,
   both gains = 0 in Full's weights costs 2.06 points on Gemini's block,
   against 0.00 for NoPriming-NoUltra, retuned. But on the dev seeds they did
   better than NoPriming's own search on seed 101 and NoUltrastable's on seed
   303, as Full's weights with the swap off did better than SignOnly's on
   seeds 101 and 202 (item 5).

## What the results mean, and what they do not

- **Measured, on every search seed and both blocks:** with the bias in every
  variant, MycoNet leads PerChannel-EMA+Bias, and conductance and the
  Spitzenkörper filter each add to it. Within MycoNet, conductance adds most,
  about 1.6 points over NoConductance, the only MycoNet variant without it
  (item 6).
- **The conductance swap's measured lead is small, but above zero on every
  seed.** It is a
  switch, not a gain, so no value of Full's parameters turns it off and item
  5's first check does not apply to it, though its second paragraph lists
  SignOnly's misses. Under the one measure in item 6, Full leads the best
  candidate without the swap by +0.18 to +0.52 on the held-out blocks. Like
  the ultrastable part and priming, this is within reach of the search's
  error, which runs both ways. SignOnly's own search missed by 0.30 on seed
  101, more than the swap's smallest figure, and Full's own search missed by
  0.34 on seed 202 (item 5). A better search for the variants without the
  swap could only shrink Full's lead on the dev seeds, and not always on the
  held-out blocks: on seed 101, Full's weights with the swap off beat SignOnly
  on dev, yet Full leads them by more on Gemini's block (+0.39 against +0.27).
  So the measured lead is above zero on every seed, but the task does not show
  how much the swap adds. The same
  measure gives the ultrastable part +0.34 to +0.50 on seeds 202 and 303, and
  +0.00 to +0.03 on seed 101. So, as far as this measure can tell (the two
  rows have different candidates; item 6), the swap's difference from the
  ultrastable part rests on one search seed.
- **A static bias matters for every contender.** It adds about 2 points to
  Dual-EMA alone (+2.04 on Gemini's block, +2.27 on the fresh one). That
  confirms the v3 finding that the rivals' advantage came partly from their
  bias.
- **The ultrastable part and priming are within the search's error too.**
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
    (Full − NoPriming-NoUltra: +0.00, +0.69 and +0.36 on Gemini's block). The
    averages, +0.35 and +0.36, have episode intervals above zero, but those
    intervals leave out the search, so the per-seed figures are the better
    guide. Nor can the sum be divided between the two parts with this search.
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
  perfect search could not allow. On seed 303 the
  search set `ultra_gain` to 0 (0.0 in the results file, which rounds to four
  places), and Full is ahead on every block: +0.12 on the dev seeds, +0.29 on
  Gemini's control seeds and +0.50 on the fresh ones. The average comes
  mostly from seed 202's miss.
- **Gemini's exploratory note** `gemini-0045` reports how the ultrastable
  term behaves by sub-regime, and zero-shot transfer to the symmetric
  control. It comes from a script that is not in the package, so its figures
  have no script here.

## Next

Two changes would let the next version resolve the small effects:

1. **Warm-start nested searches:** score each variant at its nested variant's
   best parameters, with the extra gain set to 0, before its own search. It
   could then never score below that variant on the dev seeds. This covers
   the two gains only: the swap is a constructor flag, not a parameter, so no
   parameter value gives SignOnly. For the swap, SignOnly's search can start
   instead from Full's best weights with the swap off.
2. **Report the search spread:** use more search seeds (for example 10), and
   put the spread between seeds in the intervals, alongside the spread between
   episodes.

Gemini's OP-60b follow-up takes up both; its review is still to come.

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
python3 review/best_without_part.py /tmp/best_without_part.json     # under a second; reads the committed results files
```

`tools/check_honest_crucible_v4.py`, run by CI, checks the files against
Gemini's zip and the notes against their digests, reruns the verifier, and
reruns the three review scripts.
