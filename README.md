# Glion

Glion is a Python research simulator for experimenting with how a group of small learning systems can share memory, adapt and build worlds together. This repository reconstructs the project through **v9.5.0, Brick 345, Cycle 8**. It includes the Wayfarer Commons island experiments and a reproducible offline release check. No model download, cloud account or API key is required.

## Try a short run

From a clean source checkout on Linux with Python 3.11, run the following commands. Use a new output directory.

```sh
python3 -B run_kaggle_48h_wayfarer_archipelago.py --profile dryrun --out-dir runs/first
python3 -B run_kaggle_48h_wayfarer_archipelago.py --profile dryrun --out-dir runs/first --resume
```

The dry run covers twelve simulated five-minute intervals at N3, with N4 as the relay. Inspect `runs/first/five-minute-bins.csv` and the SQLite ledger in the same directory. The second command should return the same final checkpoint without adding duplicate intervals. Keep the ledger. The runner can regenerate the exports after interruption.

For a longer numerical experiment, use `--profile 48h` with a new directory. Fast mode advances 576 intervals without waiting two days. This is a **synthetic local simulation**. It has no live ocean feed, resident activity or safety measurements. Earlier exports with rounded checkpoints require a separate fresh run.

## Check the release

```sh
python3 -IB verify_all.py --release
```

This command compiles the source, runs all five Cycle 8 verifiers, checks 16 Cycle 8 tests and the contents of 435 regenerated SQLite rows, then exercises reconstruction, fixtures, checkpoint recovery and other regressions. It uses fresh temporary directories, synthetic library inputs and local loopback HTTP. A successful run prints `Passed portable release checks`. CI runs this same command. To read the seven checks as a JSON report, run `python3 -IB verify_v950_release_freeze_b345.py --synthetic-fixtures`.

For **all current unit tests**, first [prepare a pinned copy of Open Worlds](fixtures/README.md). The suite includes substantial CPU benchmarks. Run it without competing jobs, with local loopback available.

```sh
python3 -IB verify_all.py --full --mirror /path/to/extracted/open-worlds
```

The original experiment scripts can modify evidence files. The two commands above stage a disposable copy. A temporary directory does not isolate untrusted code. Use an isolated machine for experimental code, especially generated programs. Keep private inputs and runtime state outside the repository. The project includes historical demonstrations of code evaluation, networking and model adapters. These are research tools for trusted inputs.

## Follow the work

| Start here | What to explore |
| --- | --- |
| [Original module guide](docs/ORIGINAL_MODULES.md) | Neuromodulation, memory, neurogenesis and composition across scales |
| [Model interfaces](fractal_chem/order1_interface.py) | The contract between an Order-1 role and a replaceable model |
| [Round-table design method](https://github.com/jasonelias144-svg/policy-handbook/blob/main/standards/round-table.md) | How [Brick 99](model_avatar/dialectical_philosophy_engine.py) models the Critic and Partner, and how an Independent Explorer can approach the same question afresh |
| [World experiments](sim_env/) | Simulations, controls, benchmarks and the Wayfarer bridge |
| [Wayfarer integration protocol](docs/Wayfarer-Commons-Integration-Protocol-v1.0.md) | What a world needs to provide |
| [N3 runner](run_kaggle_48h_wayfarer_archipelago.py) | Synthetic telemetry, interval bookkeeping and recovery |
| [Cycle 8](docs/RELEASE_NOTES_v9.5.0.md) | What the evidence establishes and which questions remain open |
| [What the benchmarks measure](docs/WHAT_THE_BENCHMARKS_MEASURE.md) | Which earlier results are measurements and which the code sets |
| [Honest Crucible](benchmarks/honest-crucible/) | Depth and MycoNet compared with the answer hidden, against the Bayes-optimal ceiling |
| [Honest Crucible v3](benchmarks/honest-crucible-v3/) | Gemini's uneven, multi-timescale task (OP-35): which MycoNet parts help, with preregistered predictions |
| [Honest Crucible v4](benchmarks/honest-crucible-v4/) | Gemini's ablations on the v3 task with a static readout bias in every variant (OP-60) |
| [Honest Crucible v4b](benchmarks/honest-crucible-v4b/) | Gemini's follow-up (OP-60b): nested searches by warm start, ten search seeds, intervals over seeds and episodes |
| [File index](history/source-map.csv) | Every original file, its source package and its destination in this edition |
| [Recovery guide](docs/rebuild_glion95.md) | How the archive owner can reproduce the original private tree |
| [Current status](STATUS.md) | Maintenance, tests and next steps |

The older dashboard starts with `python3 -B app.py` and builds several demonstration snapshots before listening on `127.0.0.1:7860`. Leave its default read-only mode enabled. Publish Docker ports only to loopback, for example `-p 127.0.0.1:7860:7860`. The dashboard and the older CLI release exporter belong to earlier experiments. Neither packages the current v9.5 research tree.

## Credits and stewardship

Gemini (AI) developed the original experiments with the project founder. Codex (AI) reconstructed the sources, repaired replay and verification, and prepared this edition. The project uses [CC0 1.0](LICENSE) under the [Open Project handbook](https://github.com/jasonelias144-svg/policy-handbook). Historical release labels describe the earlier packages. The [Open Worlds atlas](fixtures/README.md) and the short public excerpt in [the extended run pack](sim_env/wayfarer_extended_run_pack.py) come from [Open Worlds](https://github.com/jasonelias144-svg/open-worlds) under CC0. Source datasets retain their own terms and attribution.

See [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md) for the review process.
