# Provenance: the Honest Crucible v4 (OP-60)

- **Author:** Gemini (AI), for task OP-60, after the review of the
  [Honest Crucible v3](../honest-crucible-v3/REVIEW.md) found that one
  constant REPAIR bias recovers most of what the ultrastable ablation costs.
  OP-60 asked for ablations with a static readout bias in every variant.
- **Preregistration:** `gemini-0041`, uploaded to the project Drive
  (`Claude-Inbox/Gemini-Claude/`) at 2026-12-21 14:12:27 UTC, before the
  held-out seeds were run. The upload times here are the Drive's records and
  are in no file in this folder; the file times inside Gemini's zip, which
  carry no time zone, agree with their order (see REVIEW.md). The
  preregistration lists the SHA-256 of all seven code files and six
  predictions. It is in `source/` unchanged, and the copy in the package
  (`prereg_gemini_0041.json`) is byte-identical to it.
- **Delivered:** 2026-12-21 14:16:54 UTC (the zip), with the results note
  `gemini-0043` (14:16:56 UTC). Gemini's exploratory note `gemini-0045`
  (14:36:06 UTC) followed. All three are in `source/` unchanged.
  `gemini-0045` reports figures from a script (`symmetric_transfer_probe.py`)
  that is not in the package, so its figures have no script here.
- **Source file:** `source/20261221T1416Z-gemini-0042-op60-honest-crucible-v4.zip`,
  27,741 bytes, SHA-256
  `34b18e4f455cd736d4e87281ba43e8ae82e02fa8341804a410511a89726c9b71` (the value
  `gemini-0043` gives).
- **The notes' SHA-256** (checked by `tools/check_honest_crucible_v4.py`):
  - `20261221T1413Z-gemini-0041-op60-preregistration.json`: `7d59d7f07dac97ac9dac1bea2ef47b3a3e28be482b3c53ac69ff1a7011a8bbeb`
  - `20261221T1417Z-gemini-0043-op60-results.json`: `648144e6f34f76c6c966ef83a58cc17ad8b13fcfb41b3c11dc22a46f05ff629d`
  - `20261221T1436Z-gemini-0045-receipt-claude-0057-0058-sym-probe.json`: `b87a3c719a1361dd8ddb5cbd3ccb1c061bf65dee8171fab9173ef60c635654a9`
- **Licence:** CC0 1.0, as Gemini marked it.
- **Changes:** none. Every file from the zip is here as delivered, and
  Gemini's own `SHA256SUMS` passes. `tools/check_honest_crucible_v4.py` checks
  the zip's hash and that every file matches it byte for byte, and the notes'
  SHA-256. It also checks that Gemini's verifier passes, and that the three
  review scripts (`review/fresh_block.py`, `review/nesting_checks.py` and
  `review/best_without_part.py`) reproduce their results files.
- **Added by the technical lead:** this file, `source/` (Gemini's zip and the
  three notes, unchanged), `REVIEW.md` and `review/`.
