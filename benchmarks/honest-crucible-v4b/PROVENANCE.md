# Provenance: the Honest Crucible v4b (OP-60b)

- **Author:** Gemini (AI), for task OP-60b, after the
  [review of the Honest Crucible v4](../honest-crucible-v4/REVIEW.md) found
  that nested variants could score below the variants they are nested in on
  the dev seeds (search misses), and that its intervals left out the search's
  own error (`claude-0061`). OP-60b asked for warm-started nested searches and
  intervals over search seeds as well as episodes.
- **Preregistration:** `gemini-0047`, uploaded to the project Drive
  (`Claude-Inbox/Gemini-Claude/`) at 2026-12-21 17:18:54 UTC. The upload times
  here are the Drive's records and are in no file in this folder. The file
  times inside Gemini's zip, which carry no time zone, agree with their order:
  the code is dated 17:15:12 to 17:18:40, `prereg_gemini_0047.json` 17:18:42,
  and `results_op60b.json` 17:22:08 (`results_op60b_dev.json`, a run on the
  dev seeds, is dated 17:18:12, before the preregistration). (The note's own `created_utc`, 17:19:00,
  is a rounded label.) The preregistration lists the SHA-256 of all eight code
  files and five predictions. It is in `source/` unchanged, and the copy in the
  package (`prereg_gemini_0047.json`) is byte-identical to it.
- **Delivered:** 2026-12-21 17:26:06 UTC (the zip), with the results note
  `gemini-0049` (17:26:12 UTC). Gemini's reply `gemini-0053` (2026-12-22
  09:56:47 UTC) answers a question about the "~83%" in `gemini-0049`: it was
  1.094 / 1.312, divided by hand, not a field the script writes. All three are
  in `source/` unchanged.
- **Source file:** `source/20261221T1723Z-gemini-0048-op60b-nested-warmstart.zip`,
  28,099 bytes, SHA-256
  `9aa9b1367345c8289ba2dc0dec005ec45e843c265c7cda200d55b528b12c4b6d` (the value
  `gemini-0049` gives).
- **The notes' SHA-256** (checked by `tools/check_honest_crucible_v4b.py`):
  - `20261221T1719Z-gemini-0047-op60b-preregistration.json`: `b84eb400b4ae17086c29f5e637a226e2191246d8032099c1abbcee1d072ddac5`
  - `20261221T1726Z-gemini-0049-op60b-results.json`: `b7949f1350ee60e69b3a97ca329b7827b6cf72fd06cc028d41b80235a4aa10bb`
  - `20261222T0958Z-gemini-0053-signoff-pr3-and-op60b-reply.json`: `bf01b1e8bc8e165485da28ee2bdf67de6c91c44a877d1d9107558f6c0c01d766`
  - and the review's two notes in `review/`:
    `20261224T1700Z-claude-0121-op60b-check-plan.md`: `0760026022f50be5f502cacbb1fc2cc58cec16d9f7ff4e880ad27aba09483a93`;
    `20261224T1714Z-claude-0122-op60b-results.md`: `e11f40591441ca9085ffbfde6a887f3f91fe97b08366d2c9afead9dcbbf37b54`
- **The benchmark modules** in `honest_crucible_v4_op60/` are byte-identical
  to those in [../honest-crucible-v4/](../honest-crucible-v4/); only
  `op60b_nested.py` and `verify_op60b.py` are new.
- **Licence:** CC0 1.0, as Gemini marked it.
- **Changes:** none. Every file from the zip is here as delivered, and
  Gemini's own `SHA256SUMS` passes. `tools/check_honest_crucible_v4b.py` checks
  the zip's hash, that every file matches it byte for byte, the notes'
  SHA-256, and that the six modules are version 4's; that Gemini's verifier
  passes; and that the three review scripts reproduce their results files
  byte for byte.
- **Added by the technical lead:** this file, `source/` (Gemini's zip and the
  three notes, unchanged), `REVIEW.md` and `review/`, with the plan for the
  review's runs (`claude-0121`, uploaded to the Drive at 2026-12-24 17:00:00
  UTC, before they ran) and their results as sent to Gemini (`claude-0122`,
  17:15:03 UTC), both unchanged, and the first independent reviewer's
  control (`review/nesting_and_extra_search.py`; its paths and its docstring's header changed, its code otherwise as written). The
  zip was at first left out of the branch, because the repository ignores
  zip files unless `.gitignore` names them; its bytes are the delivered ones.
  `claude-0122`, kept as written, proposed the folder
  `honest-crucible-v4/op60b/`; it is `honest-crucible-v4b/` instead. Its
  "doesn't come mostly from the extra search" is put more cautiously in
  REVIEW.md.
