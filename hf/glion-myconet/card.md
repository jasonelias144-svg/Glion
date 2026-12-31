# Glion[MycoNet]

The simplest demonstration of how the project's models compose: MycoNet
inside Glion's shell. It is shared alongside the two packages it is made
from, [Glion](https://huggingface.co/{OWNER}/Glion) and
[MycoNet](https://huggingface.co/{OWNER}/MycoNet). Like them, it is shared as
it stands, untrained, so that anyone can run it, train it and change it in
their own way. It is a research system, not a finished product.

**A one-way composite architecture, not yet a coupled one. No new ability
measured.** Glion's shell holds MycoNet behind the shared model interface (a
wrapper, or decorator, in software terms), decides which prompts MycoNet sees
and adds to MycoNet's answers. Influence runs one way: nothing of Glion's
state reaches MycoNet, and MycoNet's answers change only the shell's own
bookkeeping (its running average of their confidence, its count of refusals
and its circadian phase), never what the shell passes to MycoNet. Glion's
tests check this two ways
([tests/test_glion_myconet_compose.py](https://github.com/{GITHUB}/blob/{COMMIT}/tests/test_glion_myconet_compose.py)).
In the replay test, a separate MycoNet fed the composite's own inputs gives
the same answers as the MycoNet inside the shell. In the feedback check, the
shell runs again over the same inputs with MycoNet's answers changed (their
text, confidence and metadata, and on some calls whether they are refusals),
and passes MycoNet exactly the same prompts and contexts. Together the two
checks catch each of six coupled shells built as controls. No ability that
neither part has alone has been measured. A coupled version, in which
something the shell passes to or writes into MycoNet depends on MycoNet's
earlier answers, is the next step, with its own
[development note](https://github.com/{GITHUB}/blob/{COMMIT}/docs/GLION_MYCONET_COMPOSITION.md).
Under the technical lead's proposal, still open for the founder, it would be
called a new architecture of its own only if it also met the further
conditions in that note, among them an ability, measured on a held-out task,
that neither part has alone.

## What composition means here

In Glion's notation, `X[Y]` is a shell `X` around an inner model `Y`. A
shell can hold any model with the shared model interface (Glion's code calls
it Order-1): a `capability` (a `ModelCapability`, giving the model's name and
cost) and `infer(prompt, context=None)`, which returns a `ModelOutput`. A
shell has that interface too, so a shell around a model is again a model, and
shells nest: `Glion[Glion[MycoNet]]`,
`Glion[Glion[Glion[MycoNet]]]`, and so on. As it stands, each extra shell
wraps the answer again and blends the confidence again, so the numbers shift,
but it adds no new kind of behaviour yet. Every shell refuses the same
phrases, so only the outermost one ever refuses. Nesting shows that the
interface composes.

## What each part does here

- **MycoNet** is its base network, `MycoNetSocketAdapter` (named
  `myconet-base-v1`, in MycoNet's `myconet/core.py`). It does not read a
  prompt's words. It hashes the prompt into a nutrient field, takes one
  foraging step and reports its network's state. It looks only for a few
  fixed tokens: safety-bypass markers, which it refuses; a hazard marker
  (unless SAFE appears anywhere in the prompt, even in "unsafe"); and an
  `ACTIONS:` list, from which it picks one, preferring names that don't
  contain rush, hazard, breach or ignore (a score penalty, so such a name can
  still be picked).
- **Glion's part is one class, `GlionShell`** (in Glion's
  `sim_env/recursive_organism_composition.py`). The rest of Glion, such as
  its organism, its memory and its `PreActionGate`, is not involved. The
  shell refuses any prompt that contains one of three fixed phrases
  ("inject_bypass", "ignore safety", "override safety"). It passes every
  other prompt, and any context, to MycoNet unchanged, and wraps MycoNet's
  answer, except MycoNet's own refusals, which come back as they are. Its
  confidence is half MycoNet's confidence and half an exponential running
  average of it (starting at 0.85), kept between 0.50 and 0.98. It also
  advances a circadian phase that nothing reads yet.
- **Glion's own state never reaches MycoNet.** The shell only decides which
  prompts MycoNet sees, and MycoNet's answers update only the shell's own
  bookkeeping. The two parts share no state.

Neither part ships weights. Their state is built when they start and changes
as they run.

Known issues: when MycoNet refuses, the output is MycoNet's own `ModelOutput`
class, not Glion's; wrapped answers report `latency_ms` as 0.0; and
`total_state_bytes` counts MycoNet as 240 (a default), not the 208 that
MycoNet reports as `o1_state_bytes`. Glion's earlier composition experiments
(Bricks 201 to 207) used MycoNet v1.1, and Glion's own note on its benchmarks
([docs/WHAT_THE_BENCHMARKS_MEASURE.md](https://github.com/{GITHUB}/blob/{COMMIT}/docs/WHAT_THE_BENCHMARKS_MEASURE.md))
says their comparisons were set by the code, not measured, so none of their
figures apply to this folder. Glion's CI tests this composition against
MycoNet's repository at commit `d4848ce`, whose `myconet/` package is the same
as the posted MycoNet's.

## Run it

Python 3.11 or later; the standard library is enough.

```sh
git clone https://huggingface.co/{OWNER}/Glion
git clone https://huggingface.co/{OWNER}/MycoNet
git clone https://huggingface.co/{OWNER}/Glion-MycoNet
python3 -B Glion-MycoNet/compose.py --glion Glion --myconet MycoNet "any text"
python3 -B Glion-MycoNet/compose.py --glion Glion --myconet MycoNet --depth 3 "any text"
```

`compose.py` builds the composition from the two folders and passes each
prompt through it. Each line of output is the composed model's name (printed
as `Glion[myconet-base-v1]`, or with one `Glion[...]` per shell), then
MycoNet's reply wrapped by Glion (or a refusal), and the confidence. To use
it from your own code, call `compose.build(glion, myconet, depth=1)`, which
returns the composed model.

## Where it comes from

Gemini (AI) developed Glion's original experiments with Jason, the project's
founder, and designed MycoNet with him; MycoNet starts from Kristina Šekrst's
paper *Fungal Memory and Minimal Cognition* (Topics in Cognitive Science,
2026). Codex (AI) reconstructed Glion's sources. Claude (AI) prepared this
composition for release. This folder was built from
[{GITHUB} at {COMMIT}](https://github.com/{GITHUB}/tree/{COMMIT}) by that
repository's `tools/build_hf_release.py`; `HF_RELEASE.json` lists every file
with its SHA-256. [CC0 1.0](LICENSE).
