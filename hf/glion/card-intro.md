> **About this release.** Glion is shared here as it stands, untrained, so that
> anyone can run it, train it and change it in their own way. It is Python
> code with no neural weights; its core needs only Python's standard library,
> and some benchmarks under `benchmarks/` use NumPy. What Glion learns is kept
> in SQLite stores that it creates when it runs and fills as it runs; none is
> included here. Models plug into it through one interface,
> `infer(prompt) -> output`, so you can place a model of your own inside it.
> It is a research system, not a finished product.
>
> This folder was built from
> [{GITHUB} at {COMMIT}](https://github.com/{GITHUB}/tree/{COMMIT}) by the
> repository's `tools/build_hf_release.py`. `HF_RELEASE.json` lists every file
> with its SHA-256. The repository's own working files (its agent
> instructions and status notes) are left out; everything else is as it is
> there. MycoNet is shared as [MycoNet](https://huggingface.co/{OWNER}/MycoNet),
> and Glion wrapped around it as
> [Glion-MycoNet](https://huggingface.co/{OWNER}/Glion-MycoNet).
