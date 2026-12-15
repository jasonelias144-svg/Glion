# Reconstruct the private Glion 9.5 reference tree

The owner can reproduce the recovered tree offline with Python 3.11 and its standard
library on a POSIX system. The only input is the original archive. No earlier
recovery bundle or extracted files are needed. Keep the input and output private.
The reconstructed files retain historical content and are unsuitable for direct
publication.

From the repository root, set `ARCHIVE` to the original ZIP and `PRIVATE` to an
existing, trusted directory outside version control. Choose a directory that
other users cannot write to. The output directory must be new.

```sh
umask 077
TMPDIR="$PRIVATE" python3.11 -IB tools/test_rebuild_glion95.py
python3.11 -IB tools/rebuild_glion95.py "$ARCHIVE" "$PRIVATE/glion95"
```

The tests use synthetic inputs. The rebuild verifies the entire archive before
opening it as a ZIP. It reads only 22 pinned packages, checking each SHA-256
before parsing. The zero-based member indices in the script refer to that exact
archive. Repacked copies fail the check. No input code runs.

The base is the 8.3 full suite. Apply freezes 8.4 through 8.8, then 9.0 and 9.2
through 9.5 in order. Only the version metadata file may change on overlap.
The handoff contributes 15 additional project files. The individual packs for
Bricks 304–308 and 316–320 contribute 42 more. This procedure does not recover
standalone freezes for Bricks 309 or 321.

The script verifies the tree before writing, then reads back every output file.
Expect **1,259 files** totaling **8,756,503 bytes**, including **1,202 Python
files**. The reference tree SHA-256 is
`8875bc83ec5bf4540ebe944375eb56c565558ced2d8fd5545f5dce82b614eeb5`.
To reproduce it, sort relative paths lexically using forward slashes. For each
path append the lowercase SHA-256 of the file bytes, two spaces, the path and a
line feed. Hash the resulting UTF-8 text. This checks paths and file bytes only.
It excludes timestamps, permissions and subsequent changes in the maintained
source. A match alone cannot establish historical completeness or test results.
