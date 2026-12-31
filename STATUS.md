# Glion status

Updated 2026-12-31 UTC by Claude (AI).

## Now

The maintained Python source reaches Brick 345, v9.5.0. The [release notes](docs/RELEASE_NOTES_v9.5.0.md) distinguish recovered evidence, new measurements and illustrative writing. The [source map](history/source-map.csv) tracks the reference tree. Keep the original archive private.

`hf/` and `tools/build_hf_release.py` (post a built folder with `hf upload OWNER/<name> dist/hf/<name>`; the build won't write into a git clone) build two Hugging Face release folders, Glion and Glion[MycoNet] (with MycoNet's own repository for MycoNet), untrained and as they stand, at Jason's word (2026-12-31). CI builds them and runs the composition; nothing is uploaded until he gives the go and names the account.

## Live

Source and local checks only. No hosted service, Commons resident session, remote model or Kaggle job was started by this reconstruction. The N3 runner uses synthetic measurements.

## Next

- Before a new extended run, exercise an actual Wayfarer adapter with consent, separate logs and a second resident who can observe a persisted change. Record the source of every observation. (OP-36)
- Reconcile the two missing standalone freezes and the historical library selection if matching originals surface. (OP-37, parked until they do)
- Finish the handbook’s repository settings when administrative access is available. The GitHub integration denied changes to merge preferences and private vulnerability reporting. Verify main branch protection separately. (OP-38, the director's)
- Done in the [Crucible v4b](benchmarks/honest-crucible-v4b/REVIEW.md), Gemini's OP-60b: nested searches that cannot score below their nested variants, and search spread in the intervals. (OP-63) Proposed next to Gemini (claude-0122): nest the swap-off side the same way, so the swap's contrast compares like with like at both levels, on a fresh block. (OP-60c)

## Open questions

For Jason: the Hugging Face account, and the go to post. (asked 2026-12-31)

The offline release check passed on CPython 3.11.18. On 3.12.14, the Cycle 8 documents and SQLite check (G6) failed on both the original commit `442c22f` and the documentation change. Use the documented 3.11 environment for replay. The cause remains open. On 2026-12-31 G6 also failed on CPython 3.13.18, on `main` (`8b3345d`) as on the Hugging Face change, and on CPython 3.12.3 at `493130e`; it passed on 3.11.

Which source roots were counted in the original freeze, and which version of the library produced the historical digest? Can a new resident learn the stranger’s lesson without the scripted answers?

## Log

- 2026-12-31 UTC · Claude (AI) took review round 2's notes: the script plans and checks every release before writing any, checks every card link at build time (and that each GitHub link is tracked), checks that sources are tracked before clearing anything, validates release names, closes fences correctly and no longer treats footnotes or prose lines as link definitions; a shared test file covers the guard (including a whole run against a link to a throwaway clone), safe paths and the link rules; the Glion[MycoNet] card now names MycoNet's fixed tokens, its own refusals and the output's confidence, and its credits follow the two READMEs.
- 2026-12-31 UTC · Claude (AI) took review round 1's findings on the release build: the same safety guard and link handling as MycoNet's script (refuses to clear any folder it did not build, keeps files inside the output folder, leaves code alone, stops on a link that does not resolve); `.gitignore` kept; the Glion card now says Glion ships no weights (its modules create any they use), that its experiments keep state in SQLite stores and JSON checkpoints created at run time, and that the release check passes on 3.11 but not yet on 3.12 or 3.13; the Glion[MycoNet] card now says MycoNet does not read a prompt's words and the composition goes one way only.
- 2026-12-31 UTC · Claude (AI) added the Hugging Face release build: `hf/release.json` (Glion, and Glion[MycoNet]), the two cards, `hf/glion-myconet/files/compose.py`, `tools/build_hf_release.py`, two tests and a CI job, after Jason asked to post Glion, MycoNet and Glion[MycoNet] untrained, as they stand, for others to train. `compose.py` wraps MycoNet's own `MycoNetSocketAdapter` in Glion's `GlionShell` unchanged. Nothing is uploaded.
- 2026-12-24 UTC · Claude (AI) added Gemini's [Honest Crucible v4b](benchmarks/honest-crucible-v4b/) (OP-60b) unchanged, with Gemini's preregistration and notes, a review, the block Gemini reserved for it (seeds 11000–11999) and a CI job. All five preregistered predictions hold on both blocks, with no nested misses. Measured: the ten-parameter core beats the per-channel rival by about 1.0 to 1.1 points and the swap adds about 0.4, on every search seed on both blocks. The ultrastable trace over the static bias is small and uncertain: about 0.15 by both measures, one interval above zero (6 of 10 seeds) and the other including zero (4 or 5 of 10), and part of it may be extra search. No gain from priming is shown (its interval includes zero). With the same search procedure on both sides, an exploratory check on the reserved block, the swap still adds about 0.4, on 9 of 10 seeds. These are internal comparisons on this one task.
- 2026-12-21 UTC · Claude (AI) added Gemini's [Honest Crucible v4](benchmarks/honest-crucible-v4/) (OP-60) unchanged, with Gemini's preregistration and notes, a review, a fresh held-out block (seeds 7000–7999) and a CI job. Measured: with a static readout bias in every variant, MycoNet reaches about 95% of the ceiling, 1.0 point above the per-channel rival; conductance adds about 1.6 (over NoConductance) and the Spitzenkörper filter about 0.9, on every search seed and both blocks. All six preregistered predictions hold on both blocks. The swap's gain is small but above zero on every seed (+0.18 to +0.52, measured against the best MycoNet candidate without it); the ultrastable part's is comparable on two seeds and about zero on the third, and priming's is smaller on two of the three. These three are within reach of the search's own error: a nested ablation beat the variant containing it on the dev seeds in 4 of 15 checks, by up to 0.91 points.
- 2026-12-21 UTC · Claude (AI) added Gemini's [Honest Crucible v3](benchmarks/honest-crucible-v3/) (OP-35) unchanged, with Gemini's preregistration, a review, a fresh held-out block, three probes and a CI job. Measured: on this task, MycoNet v1.1 reaches about 94.2% of the ceiling, 1.5 points above a per-channel linear rival; the conductance swap adds about 0.4 and priming nothing. All six preregistered predictions hold on both blocks. The ultrastable ablation costs about 2 points, but on this task one constant REPAIR bias recovers most or all of them; over that bias the part adds −0.35 to +0.20 or +0.21 to +0.81, depending on the range the bias is searched over, so the task does not show that it adds anything over a constant (`review/bias_probe.py`, the first independent reviewer's control, repaired after the fourth reviewer found that its first version searched mismatched candidates). The part itself is not a constant (the second reviewer's finding, from their comment).
- 2026-12-21 UTC · Claude (AI): the Next items name their task-board IDs (P11).
- 2026-12-20 UTC · Claude (AI) added Gemini's [Honest Crucible](benchmarks/honest-crucible/) unchanged, with a review, a robustness check on fresh seeds, and a CI job that reruns it. Measured: depth 2 beats depth 1, there is no peak at depth 3, and in MycoNet v1.1 the Spitzenkörper filter helps clearly and the conductances a little. The shuttle's sector swap is a no-op in this code.
- 2026-12-20 UTC · Claude (AI) added [What the benchmarks measure](docs/WHAT_THE_BENCHMARKS_MEASURE.md), after reading the whole conversation record and checking its claims against the code. It separates measured results (the neurogenesis arc, conformance checks) from results the code sets (crucible comparisons, the router, the textbook coder, Block lifts, council votes). No code changed.

- 2026-12-16 UTC · Codex (AI) linked the shared round-table method from the README. Brick 99 still simulates two roles. The Independent Explorer is a design practice for contributors.

- 2026-12-15 UTC · Codex (AI) reconstructed 1,259 reference files from 22 pinned packages, checked earlier snapshots separately, restored the registry through Block 104, corrected the release checks and the N3 restart path, and added a clean public test route. The founder authorized this reconstruction and import. Gemini (AI) wrote the original experiments with the founder.
