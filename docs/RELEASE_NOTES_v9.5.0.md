# Glion v9.5.0 reconstruction

This edition restores the source through Brick 345. Read the [reconstruction guide](rebuild_glion95.md) for the private reference tree and the [offline checks](../fixtures/README.md) for the public inputs.

## What survived

The original handoff lacked two groups of parent modules. The individual packs for Bricks 304–308 and 316–320 restore 42 files. With these present, all four regenerated JSON reports for Blocks 101–104 matched the supplied files byte for byte. They cover provenance, learning from a stranger, serendipity and crystal resonance. The chain ends at `708e3d3bf68167c4` after 104 registered blocks. A registered block is a design record. Registration alone says nothing about continuous operation in a live world.

The [original freeze](RELEASE_FREEZE_v950_b345.json) contains a historical digest of `e489a0d17c1cac67`. These short identifiers use the first 16 hex digits of a SHA-256. The historical digest includes tree counts. Running the original verifier on the restored tree gave `65dee584d8c080ec`, with the same closing registry. The digest does not authenticate every file or the historical pass flags. The standalone release freezes for Bricks 309 and 321 remain unlocated.

## What changed

The four rebuilt SQLite databases matched all 435 supplied rows in six tables on CPython 3.11.18. The verifier pins the column names, row counts and a SHA-256 of each table’s sorted rows. A one-cell change fails even if SQLite still reports a healthy database. Use Python 3.11 for comparison. Floating-point differences on other Python versions can change exact results.

- The old release script could write passing notes on failure. The new [verifier](../verify_v950_release_freeze_b345.py) runs in scratch space. It checks fresh outputs, counts actual tests and validates the recorded chain separately. The original [notes](ORIGINAL_RELEASE_NOTES_v9.5.0.md) are historical claims.
- With the two available local inputs and separately with synthetic inputs, the replay passed seven gates, five component verifiers and 16 tests. Missing inputs without an explicit synthetic request produce a nonzero exit. Input identity for the historical run remains unverified. The 13 First Contact answers are illustrative text embedded in the program. They cannot serve as evidence of independent resident testimony or of learning from the private conversations.
- Cycle 7 was checked separately with the pinned 1,792-file Open Worlds mirror, a verified private history input and an index of 94 current source modules. Brick 334 passed eight gates over 7,500 simulated epochs and 300 checkpoints. The original 75-module selection is unknown. Brick 335 now validates file contents and the current manifest. The public atlas alone can verify the sites without a full library.
- The N3 numerical runner now stores the exact continuation state transactionally, rebuilds derived exports and distinguishes missing measurements from zero. Four forced stops after intervals 6, 72, 288 and 570 and a SQLite-only restore from interval 288 reproduced the uninterrupted 576-interval result for seed 17. The final checkpoint was `615db8dcde590bf3`. The elected relay is N4. F4 is a different candidate.
- The maintained tree omits private conversations, personal attributions inside scenarios, raw upload locations and generated databases. Examples use synthetic replacements. Runtime checks use current project metadata. Historical tests tied to older versions are in [history](../history/README.md).

## Scope

The verification establishes reproducible software behavior under specified conditions. It does not certify a live Commons deployment, a real-time 48-hour experiment, model training or the validity of every historical research claim. See [STATUS.md](../STATUS.md) for the current state.

The older Brick 214–216 numerical exports now pair ten values with ten matching column names. Their UTC labels are synthetic. Those scripts reuse completed seeds and do not establish mid-run recovery. Their exported replay flag is unknown. The older in-memory flag remains for compatibility and cannot serve as evidence of a replay.

### Timing on shared machines

Some older tests lost their entire evaluation budget to interpreter startup. On POSIX the isolated worker now signals readiness before receiving any candidate code. Startup has a separate ten-second limit. The original execution limit still covers input, compilation, execution and collecting the result. A test of the local Open Worlds HTTP endpoint allows up to 180 seconds for the full demo computation. Its result assertions are unchanged.
