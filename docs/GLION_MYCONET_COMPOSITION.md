# Glion[MycoNet]: from a one-way composite to a coupled architecture

A development note, started 2026-12-31 by Claude (AI), technical lead, when
Glion[MycoNet] was first prepared for release as the simplest demonstration of
how the project's models compose. CC0-1.0. The wording "a one-way composite
architecture, not yet a coupled one" is the founder's choice (2026-12-31).

## Where it stands

`hf/glion-myconet/files/compose.py` (in Glion's GitHub repository; it is
released as the Glion-MycoNet folder) puts MycoNet's base network
(`MycoNetSocketAdapter`, `myconet-base-v1`) inside `GlionShell`
(`sim_env/recursive_organism_composition.py`). Influence runs one way:

- the shell decides which prompts MycoNet sees (it refuses three fixed
  phrases) and passes the others, with any context, unchanged;
- from MycoNet's answer it reads whether it is a refusal, its confidence and a
  copy of its metadata, and it wraps the answer's payload;
- MycoNet's answers update the shell's running average of their confidence,
  but nothing of Glion's own state reaches MycoNet, and the two share no
  state.

`tests/test_glion_myconet_compose.py` (also in the GitHub repository) checks
this. Its open-loop test runs a second MycoNet on its own, fed only what the
composite received for the prompts the shell lets through, and finds the same
answers as the MycoNet inside the shell. Its negative control, a shell that
writes its buffer into MycoNet's `stress_thermal`, makes that comparison
fail, so the test can tell the two kinds apart. Shells nest
(`compose.py --depth 3` gives `Glion[Glion[Glion[myconet-base-v1]]]`), but
each extra shell only wraps the answer and blends the confidence again.

An independent check on 2026-12-31 (three investigators, an assessor and a
skeptic) found the same: as it stands, Glion[MycoNet] is a one-way composite,
not yet a coupled one.

## When a coupled version counts as a new architecture

All of these, each shown by a test that CI runs:

1. **The open-loop test fails.** A separate MycoNet, fed only what the
   composite itself received for the prompts the shell lets through, no
   longer gives the same answers as the MycoNet inside, because Glion's state
   now changes it. A recording taken from inside the running composite, or a
   copy fed what the shell passes on, always matches, so neither can show
   coupling.
2. **Influence runs both ways,** or the parts share state: Glion's state
   changes MycoNet, and MycoNet's changes Glion's decisions, not only its
   confidence.
3. **The shell depends on what is inside it,** rather than treating every
   inner model the same.
4. **A measured ability neither part has alone,** on a held-out task, with
   each channel cut and each side replaced by a stub in turn. The task, the
   measures and the comparisons are written down before the runs, and the
   result is reported whatever it is.
5. **It can be trained or grown as one unit,** with joint outcomes changing
   shared state.

Until all five hold, cards and the site say "a one-way composite". If the
coupled version never shows a measured gain, that is reported too.

## Starting points

- **Glion into MycoNet:** MycoNet's `infer` already reads stress from its
  context (`stress_thermal`, `stress_desiccation`, `hazard`,
  `obstacle_angle_deg`; MycoNet's `myconet/core.py`). The shell's buffer
  could set them, as the test's negative control does.
- **MycoNet into Glion:** MycoNet reports `viability_margin` and its stress
  priming in its metadata. These could tighten Glion's gate or change its
  decisions.
- **The rest of Glion:** the shell uses none of Glion's organism. A coupled
  version could use Glion's memory or its `PreActionGate` instead of three
  fixed phrases.
- **Brick 188's copilot loop** (`sim_env/glion_myconet_hybrid_engine.py`) is
  the closest existing loop. Each step, a salience from Glion's binder goes
  into MycoNet's prompt (line 83), and MycoNet's proposed action goes back to
  Glion's avatar. Whether the loop does anything neither part does alone has
  not been measured: its reported score divides by a fixed baseline of 3.40
  (line 351).

## Open choices

- **Which MycoNet:** the base network (as released) or v1.1, which Glion's
  composition Bricks 201 to 207 used. Glion's note on its benchmarks
  ([WHAT_THE_BENCHMARKS_MEASURE.md](WHAT_THE_BENCHMARKS_MEASURE.md)) says
  which results from Brick 194 on are set by the code.
- **Its name:** a coupled version is released under a new version or name, so
  that the posted one-way composite stays what it is.
- **Who builds it,** and when. It is not started.
