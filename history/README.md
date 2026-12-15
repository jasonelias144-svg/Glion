# Version-specific tests

The original aggregate checker and the tests in `release_tests/` assume earlier source trees or earlier release metadata. Some expect different, mutually exclusive versions in the same file. They are preserved here as references. Run each one in its matching historical suite at its original path. The Brick 200 capstone also has an active test for the maintained tree. The v7.2 integration test checks a component version and remains active.

Use [the current commands](../README.md#check-the-release) for this edition. The full command includes all tests under `tests/` and the recovery and fixture tests under `tools/`. Direct discovery in an unstaged checkout lacks the input mirror. The historical aggregate checker could overwrite records and should never be run in a working checkout.

## Reference inventory

The [file index](source-map.csv) records every path in the reconstructed reference tree, the handoff or individual pack used for intake, and the corresponding file in the first public import. The handoff is a recovery source. Its contents can also be built up from [earlier packages](../docs/rebuild_glion95.md). Where the maintained version replaced a document or verifier, the index points to the preserved copy when available. Content comparisons ignore changes in location. Four SQLite files contain generated state and are rebuilt during verification.

The original freeze counted 1,820 Python files, 354 test modules and 362 verifiers. Recovery yielded 1,202 Python files including 352 test modules and 360 verifiers. The original counting scope is unknown. A count discrepancy does not by itself identify absent code.
