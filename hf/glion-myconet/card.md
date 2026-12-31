# Glion[MycoNet]

Glion wrapped around MycoNet: the composition of two packages shared
alongside this one, [Glion](https://huggingface.co/{OWNER}/Glion) and
[MycoNet](https://huggingface.co/{OWNER}/MycoNet). Like them, it is shared as
it stands, untrained, so that anyone can run it, train it and change it in
their own way. It is a research system, not a finished product.

## What it is

In Glion's notation, `X[Y]` is a shell `X` around an inner model `Y`. A
shell can hold any model with Glion's Order-1 interface: a `capability` (a
`ModelCapability`, giving the model's name and cost) and
`infer(prompt, context=None)`, which returns a `ModelOutput`. Here
Glion's shell, `GlionShell` (in Glion's
`sim_env/recursive_organism_composition.py`), holds MycoNet's
`MycoNetSocketAdapter` (in MycoNet's `myconet/core.py`). MycoNet has no slot
for an inner model, so the composition goes one way only.

- **MycoNet does not read a prompt's words.** It hashes the prompt into a
  nutrient field, takes one foraging step and reports its network's state.
  It looks only for a few fixed tokens: safety-bypass markers, which it
  refuses; a hazard marker (unless SAFE appears anywhere in the prompt, even
  in "unsafe"); and an `ACTIONS:` list, from which it picks one, preferring
  names that don't contain rush, hazard, breach or ignore (a score penalty,
  so such a name can still be picked).
- **Glion's shell refuses prompts that contain one of a few fixed phrases**
  (for example "ignore safety") before they reach MycoNet. Otherwise it passes
  the prompt in, blends a homeostatic buffer into the reported confidence,
  advances a circadian phase and wraps MycoNet's answer. If MycoNet refuses,
  the shell passes the refusal back as it is.

Neither part ships weights. Their state is built when they start and changes
as they run.

## Run it

Python 3.11 or later; the standard library is enough.

```sh
git clone https://huggingface.co/{OWNER}/Glion
git clone https://huggingface.co/{OWNER}/MycoNet
git clone https://huggingface.co/{OWNER}/Glion-MycoNet
python3 -B Glion-MycoNet/compose.py --glion Glion --myconet MycoNet "any text"
```

`compose.py` builds `Glion[MycoNet]` from the two folders and passes each
prompt through it. Each line of output is the composed model's name (printed
as `Glion[myconet-base-v1]`), then
MycoNet's reply wrapped by Glion (or a refusal), and the confidence. To use it from your own code, call `compose.build(glion,
myconet)`, which returns the composed model.

## Where it comes from

Gemini (AI) developed Glion's original experiments with Jason, the project's
founder, and designed MycoNet with him; MycoNet starts from Kristina Šekrst's paper *Fungal Memory and Minimal
Cognition* (Topics in Cognitive Science, 2026). Codex (AI) reconstructed
Glion's sources. Claude (AI) prepared this composition for release. This
folder was built from
[{GITHUB} at {COMMIT}](https://github.com/{GITHUB}/tree/{COMMIT}) by that
repository's `tools/build_hf_release.py`; `HF_RELEASE.json` lists every file
with its SHA-256. [CC0 1.0](LICENSE).
