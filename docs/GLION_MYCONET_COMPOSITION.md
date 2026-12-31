# Glion[MycoNet]: from composition to a coupled architecture

A development note, started 2026-12-31 by Claude (AI), technical lead, when
Glion[MycoNet] was first prepared for release as the simplest demonstration of
how the project's models compose. CC0-1.0.

## Where it stands

`hf/glion-myconet/files/compose.py` puts MycoNet's base network
(`MycoNetSocketAdapter`, `myconet-base-v1`) inside `GlionShell`
(`sim_env/recursive_organism_composition.py`). The composition is one way:

- the shell decides which prompts MycoNet sees (it refuses three fixed
  phrases) and passes the others, with any context, unchanged;
- from MycoNet's answer it reads only whether it is a refusal, its confidence
  and a copy of its metadata;
- nothing of Glion's own state reaches MycoNet, and the two share no state.

`tests/test_glion_myconet_compose.py` checks this. Its open-loop test runs a
second MycoNet on its own, fed only the prompts the shell lets through, and
finds the same answers as the MycoNet inside the shell. Shells nest
(`compose.py --depth 3` gives `Glion[Glion[Glion[myconet-base-v1]]]`), but
each extra shell repeats the same gate and confidence blend.

An independent check on 2026-12-31 (three investigators, an assessor and a
skeptic) found the same: as it stands, Glion[MycoNet] is a composition, not a
distinct architecture. None of Glion's existing Glion–MycoNet engines (Bricks
188 to 191, the 16-colony crucible, Brick 206) couples the two either; see
[WHAT_THE_BENCHMARKS_MEASURE.md](WHAT_THE_BENCHMARKS_MEASURE.md) for which of
their results are set by the code.

## When a coupled version counts as a new architecture

All of these, each shown by a test that CI runs:

1. **The open-loop test fails.** A separate MycoNet fed only the prompts the
   shell passes no longer gives the same answers, because Glion's state now
   changes MycoNet. Use the open-loop form: a recording taken from the MycoNet
   inside the running composite matches by construction, for any shell, so
   it can't show coupling.
2. **Information flows both ways,** or the parts share state: Glion's state
   changes MycoNet, and MycoNet's changes Glion's decisions.
3. **The shell depends on what is inside it,** rather than treating every
   inner model the same.
4. **A measured ability neither part has alone,** on a held-out task, with
   each channel cut and each side replaced by a stub in turn. The task, the
   measures and the comparisons are written down before the runs, and the
   result is reported whatever it is.
5. **It can be trained or grown as one unit,** with joint outcomes changing
   shared state.

Until all five hold, cards and the site say "composition". If the coupled
version never shows a measured gain, that is reported too.

## Starting points

- **Glion into MycoNet:** MycoNet's `infer` already reads stress from its
  context (`stress_thermal`, `stress_desiccation`, `hazard`,
  `obstacle_angle_deg`; MycoNet's `myconet/core.py`). The shell's homeostatic
  buffer could set them. In a scratch trial, a shell that wrote
  `stress_thermal` from its buffer changed MycoNet's answers on 94 of 239
  passed prompts, so the open-loop test would catch it.
- **MycoNet into Glion:** MycoNet reports `viability_margin` and its stress
  priming in its metadata. These could tighten Glion's gate or change its
  confidence.
- **The rest of Glion:** the shell uses none of Glion's organism. A coupled
  version could use Glion's memory or its `PreActionGate` instead of three
  fixed phrases.

## Open choices

- **Which MycoNet:** the base network (v1.0, as released) or v1.1, which
  Glion's composition Bricks 201 to 207 used.
- **Its name:** a coupled version is released under a new version or name, so
  that the posted composition stays what it is.
- **Who builds it,** and when. It is not started.
