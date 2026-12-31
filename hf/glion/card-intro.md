> **About this release.** Glion is shared here as it stands, untrained, so that
> anyone can run it, train it and change it in their own way. It is Python
> code, and it ships no weights: any weights its modules use (for example the
> NeuroSeed units in `neurogenesis/`) are created when it runs. Its core needs
> only Python's standard library; some benchmarks under `benchmarks/` use
> NumPy. Several of its experiments keep their records and memory in SQLite
> stores, and some in JSON checkpoints, which they create when they run; none
> is included here. Models plug into it through one interface (a
> `capability`, a `ModelCapability` giving the model's name and cost, and
> `infer(prompt, context=None)`, which returns a `ModelOutput`; see
> `fractal_chem/order1_interface.py`), so you can place a model of your own
> inside it.
> Its release check is known to pass on Python 3.11; on 3.12 and 3.13 one of
> its gates fails for a reason still open. Some of its benchmark results are
> set by the code rather than measured;
> [docs/WHAT_THE_BENCHMARKS_MEASURE.md](docs/WHAT_THE_BENCHMARKS_MEASURE.md)
> says which. It is a research system, not a finished product.
>
> This folder was built from
> [{GITHUB} at {COMMIT}](https://github.com/{GITHUB}/tree/{COMMIT}) by the
> repository's `tools/build_hf_release.py`. `HF_RELEASE.json` lists every file
> with its SHA-256. Files used only to work on the repository (agent
> instructions, status notes, CI and this release's own build files) are left
> out. Its README follows this note, with links to left-out files pointed at
> GitHub; everything else is as it is there. MycoNet is shared as
> [MycoNet](https://huggingface.co/{OWNER}/MycoNet), and MycoNet's base
> network inside Glion's shell, a one-way composite architecture and the
> simplest demonstration of how the project's models compose, as
> [Glion-MycoNet](https://huggingface.co/{OWNER}/Glion-MycoNet).
