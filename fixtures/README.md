# Offline Glion checks

Run `python3 -B -m unittest tools.test_glion_fixtures` from the source root.
The checks use temporary directories. No network, conversation files, or model service is needed.

The [atlas](atlas.json) is the unchanged `wayfarer/geography/atlas.json` from
[Open Worlds at f581071](https://github.com/jasonelias144-svg/open-worlds/blob/f581071dc7c6e5680995c040ff3218c1f4553368/wayfarer/geography/atlas.json)
([CC0 1.0](https://github.com/jasonelias144-svg/open-worlds/blob/f581071dc7c6e5680995c040ff3218c1f4553368/LICENSE)).
Its source identifies the relief and surface classification datasets.

## Running individual experiments

Work in a **disposable copy without Git metadata**. The original experiment
scripts can rewrite reports, SQLite files and the library manifest. Keep private
inputs and experiment outputs out of published files.

```sh
python3 -B tools/glion_fixtures.py --root .
python3 -B verify_v950_cycle8_first_contact_b340.py
```

The default Cycle 7 input is one atlas plus the current integration protocol.
Brick 337 can check N3 and N4. The full library and private history are separate checks.

## Rebuild the full library without private inputs

Obtain the [public Open Worlds tarball](https://codeload.github.com/jasonelias144-svg/open-worlds/tar.gz/f581071dc7c6e5680995c040ff3218c1f4553368)
once and transfer it to the offline machine as `open-worlds.tar.gz`. Start in
a fresh disposable Glion copy. Extract the archive into an empty directory
outside Glion, preserving hidden files and exact bytes.

```sh
mirror=$(mktemp -d)
tar -xzf /path/to/open-worlds.tar.gz --strip-components=1 -C "$mirror"
```

If you already have Open Worlds and the pinned commit locally, you can create
the same directory offline with Git.

```sh
mirror=$(mktemp -d)
git -C /path/to/open-worlds archive f581071dc7c6e5680995c040ff3218c1f4553368 | tar -xf - -C "$mirror"
```

Use the extracted directory containing `wayfarer/` directly. A working checkout
with a `.git` directory, extra files, changed bytes or symbolic links fails the
check. The original pinned `Library-open-worlds-f581071.zip` also works as
the value of `--mirror`.

```sh
python3 -B tools/glion_fixtures.py --root . --cycle 7 --mirror "$mirror"
python3 -B verify_v940_architects_block097_b335.py
```

The preparation tool validates the names and SHA-256 hashes of all 1,792
files (44,558,568 bytes), stages the project's current protocol and indexes
its world, adapter, block and runner modules. It uses Brick 334 to replace
the scratch copy's library manifest so Brick 335 checks the actual files.
The original 75-module archipelago selection remains unknown.

## Limits of the replay

Brick 334 accepts an optional `--history /private/path/to/input` on its verifier.
It compares the supplied file with the recorded SHA-256, size and line count.
The six annotations are built into the code. The history gate fails when that
file is absent. Please keep any private history outside the checkout.

Cycle 8 uses two synthetic text samples at the paths read by Brick 340.
That experiment hashes the records. Its learners use the simulated reef,
and its thirteen answers are illustrative prose in the source. Synthetic
test results cannot verify which historical records were originally used.
