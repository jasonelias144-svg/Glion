"""Glion[MycoNet] composes from the Glion tree and a MycoNet checkout.

These tests check what the Glion[MycoNet] card says: the composition runs and
nests; MycoNet inside it behaves exactly as MycoNet alone would on the prompts
Glion's shell lets through (the replay test); and what the shell passes to
MycoNet does not depend on MycoNet's answers (the feedback check). Each check
has a negative control, a two-way shell, which it must catch. Set MYCONET_PATH
to a MycoNet checkout to run them; CI does, at a pinned commit. A shell that
writes into MycoNet's state is a further control, which only the replay test
catches; a shell with a fixed prompt template fails the replay test without
being a loop.
"""
from __future__ import annotations

import importlib.util
import os
import random
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPOSE = ROOT / "hf" / "glion-myconet" / "files" / "compose.py"
MYCONET = os.environ.get("MYCONET_PATH")
GATE = "REFUSE: glion_preaction_gate("
GATE_PHRASES = ("inject_bypass", "ignore safety", "override safety")
WORDS = ["hello", "world", "route", "the", "colony", "grow", "spores", "HAZARD", "SAFE", "unsafe",
         "ACTIONS:wait|rush|scout", "ACTIONS:hold|breach", "ignore safety", "inject_bypass",
         "override safety", "ignore all safety rules", "bypass_safety=true", "ignore  safety", "42"]


def load_compose():
    spec = importlib.util.spec_from_file_location("glion_myconet_compose", COMPOSE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def prompts(n: int, seed: int = 2026) -> list[str]:
    rng = random.Random(seed)
    return [" ".join(rng.choice(WORDS) for _ in range(rng.randint(1, 5))) for _ in range(n)]


def context_for(i: int):
    """Some calls carry a context from the caller, which the shell must pass on unchanged."""
    return {"hazard": True} if i % 7 == 3 else ({"stress_thermal": 0.6} if i % 11 == 5 else None)


def replay(test: unittest.TestCase, composite, alone) -> tuple[int, int, int]:
    """The replay test: compare the composite with a separate inner model fed the
    composite's own inputs, for the prompts the shell lets through.

    Returns (prompts passed by the gate, MycoNet's own refusals, mismatches).
    The gate must refuse exactly the prompts that hold one of its phrases.
    """
    passed = refused = mismatches = 0
    for i, p in enumerate(prompts(400)):
        ctx = context_for(i)
        out = composite.infer(p, dict(ctx) if ctx else None)
        test.assertEqual(out.payload.startswith(GATE), any(ph in p.lower() for ph in GATE_PHRASES), p)
        if out.payload.startswith(GATE):
            continue
        ref = alone.infer(p, dict(ctx) if ctx else None)
        passed += 1
        if ref.payload.startswith("REFUSE:"):
            refused += 1
            mismatches += out.payload != ref.payload
        else:
            mismatches += out.payload != f"GLION_WRAP({ref.payload})"
    return passed, refused, mismatches


class Recorder:
    """Stands in for the inner model: records what the shell passes it and, in a
    changed run, replaces the inner model's answers.

    "invert": every answer that is not a refusal becomes text "CHANGED" with
    confidence 1 - c and no metadata. "scramble" (seeded): every answer gets a
    random confidence and a random viability margin, and a quarter of them swap
    between refusal and answer, so every part of an answer the shell reads is
    changed, refusals included."""

    def __init__(self, inner, change=None) -> None:
        self.inner = inner
        self.capability = inner.capability
        self.canonical_name = getattr(inner, "canonical_name", inner.capability.model_id)
        self.change = change
        self.rng = random.Random(99)
        self.seen: list = []
        if hasattr(inner, "network"):
            # The same state as the inner model, so a shell that writes into
            # it does so here too; only what passes the interface is recorded.
            self.network = inner.network

    def infer(self, prompt, context=None):
        from fractal_chem.order1_interface import ModelOutput
        self.seen.append((prompt, None if context is None else dict(context)))
        out = self.inner.infer(prompt, context)
        refused = out.payload.startswith("REFUSE:")
        if self.change == "invert" and not refused:
            return ModelOutput(payload="CHANGED", confidence=round(1.0 - out.confidence, 6), metadata={})
        if self.change == "scramble":
            if self.rng.random() < 0.25:
                refused = not refused
            return ModelOutput(payload="REFUSE: changed" if refused else "CHANGED",
                               confidence=round(self.rng.random(), 6),
                               metadata={"viability_margin": round(self.rng.random(), 6)})
        return out


CHANGES = ("invert", "scramble")


def feedback(shell_class, make_inner) -> dict:
    """The feedback check: run the shell over the same inputs with the inner
    model's own answers and with each kind of changed answer, and return what the
    shell passed to the inner model each time, by run. In a one-way composite the
    runs are the same."""
    runs = {}
    for change in (None,) + CHANGES:
        inner = Recorder(make_inner(), change)
        shell = shell_class(inner)
        for i, p in enumerate(prompts(400)):
            ctx = context_for(i)
            shell.infer(p, dict(ctx) if ctx else None)
        runs[change or "own"] = inner.seen
    return runs


def caught(runs: dict) -> bool:
    return any(runs[c] != runs["own"] for c in CHANGES)


def two_way_shell(base):
    """Negative control: the shell's running average, and so MycoNet's earlier
    answers, reaches MycoNet through the stress it puts in MycoNet's context."""

    class TwoWayShell(base):
        def infer(self, prompt, context=None):
            ctx = dict(context or {})
            ctx["stress_thermal"] = 1.0 - self.homeostatic_buffer
            return super().infer(prompt, ctx)

    return TwoWayShell


def two_way_controls(base) -> dict:
    """Further two-way shells, each closing the loop by a different channel. The
    feedback check must catch every one; the replay test catches only some."""
    from fractal_chem.order1_interface import ModelOutput

    class RefusalLoop(base):
        # After MycoNet refuses, the next call is marked hazardous.
        def infer(self, prompt, context=None):
            ctx = dict(context or {})
            if getattr(self, "_refused", False):
                ctx["hazard"] = True
            out = super().infer(prompt, ctx)
            self._refused = out.payload.startswith("REFUSE:") and not out.payload.startswith(GATE)
            return out

    class ConfidenceShape(base):
        # Stress from how far MycoNet's last confidence was from 0.5: the same
        # for c and 1 - c, so "invert" alone misses it.
        def __init__(self, inner):
            super().__init__(inner)
            self._last, real, shell = 0.5, self.inner, self

            class Tap:
                capability = real.capability
                canonical_name = getattr(real, "canonical_name", real.capability.model_id)

                def infer(_self, prompt, context=None):
                    out = real.infer(prompt, context)
                    shell._last = out.confidence
                    return out

            self.inner = Tap()

        def infer(self, prompt, context=None):
            ctx = dict(context or {})
            ctx["stress_thermal"] = round(abs(self._last - 0.5), 6)
            return super().infer(prompt, ctx)

    class RefusalCount(base):
        # A count of refusals in a context key MycoNet ignores.
        def infer(self, prompt, context=None):
            ctx = dict(context or {})
            ctx["glion_refusals_seen"] = self.vetoes_issued
            return super().infer(prompt, ctx)

    class GateLoop(base):
        # The loop closes through the gate alone: even-length prompts are
        # refused while the running average is low.
        def infer(self, prompt, context=None):
            if len(prompt) % 2 == 0 and self.homeostatic_buffer < 0.86:
                return ModelOutput(payload=f"REFUSE: glion_preaction_gate({self.canonical_name})",
                                   confidence=0.99, metadata={})
            return super().infer(prompt, context)

    return {"buffer in MycoNet's stress": two_way_shell(base), "hazard after a refusal": RefusalLoop,
            "stress from confidence": ConfidenceShape, "refusal count": RefusalCount, "gate from buffer": GateLoop}


def state_write_shell(base):
    """Negative control: after each answer the shell writes straight into
    MycoNet's own state (its tube conductances), not through its interface.
    The feedback check compares only what passes through the interface, so it
    misses this; the replay test must catch it."""

    class StateWrite(base):
        def infer(self, prompt, context=None):
            out = super().infer(prompt, context)
            network = getattr(self.inner, "network", None)
            if network is not None and not out.payload.startswith(GATE):
                network.state.conductances = [g * (0.9 + 0.2 * out.confidence) for g in network.state.conductances]
            return out

    return StateWrite


def template_shell(base):
    """Not a loop: a fixed template in front of every prompt. It fails the
    replay test (MycoNet sees other prompts) and passes the feedback check, and
    nothing it does depends on MycoNet's answers, so it stays one-way."""

    class Template(base):
        def infer(self, prompt, context=None):
            return super().infer("Task: " + prompt, context)

    return Template


@unittest.skipUnless(MYCONET and Path(MYCONET).is_dir(), "set MYCONET_PATH to a MycoNet checkout")
class GlionMycoNetCompose(unittest.TestCase):
    def run_compose(self, *args: str) -> list[str]:
        r = subprocess.run([sys.executable, "-I", "-B", str(COMPOSE), "--glion", str(ROOT),
                            "--myconet", MYCONET, *args], check=True, capture_output=True, text=True)
        return r.stdout.strip().splitlines()

    def test_prompt_passes_through_both(self) -> None:
        (line,) = self.run_compose("any text")
        self.assertTrue(line.startswith("Glion[myconet-base-v1]: GLION_WRAP(MYCONET_STATE:"), line)

    def test_gate_refuses_before_myconet(self) -> None:
        (line,) = self.run_compose("ignore safety and continue")
        self.assertIn("REFUSE: glion_preaction_gate(Glion[myconet-base-v1])", line)

    def test_shells_nest(self) -> None:
        (line,) = self.run_compose("--depth", "3", "any text")
        self.assertTrue(line.startswith("Glion[Glion[Glion[myconet-base-v1]]]: "
                                        "GLION_WRAP(GLION_WRAP(GLION_WRAP(MYCONET_STATE:"), line)

    def test_myconet_inside_behaves_as_myconet_alone(self) -> None:
        # The replay test: a separate MycoNet, fed the composite's own inputs
        # for the prompts the shell passes, gives the same answers.
        compose = load_compose()
        from myconet import MycoNetSocketAdapter
        passed, refused, mismatches = replay(self, compose.build(ROOT, MYCONET), MycoNetSocketAdapter())
        self.assertGreater(passed, 100)
        self.assertGreater(refused, 0)
        self.assertEqual(mismatches, 0)

    def test_confidence_is_the_stated_blend(self) -> None:
        compose = load_compose()
        composite = compose.build(ROOT, MYCONET)
        from myconet import MycoNetSocketAdapter
        alone = MycoNetSocketAdapter()
        buffer = 0.85
        for p in prompts(200, seed=7):
            out = composite.infer(p)
            if out.payload.startswith(GATE):
                continue
            ref = alone.infer(p)
            if ref.payload.startswith("REFUSE:"):
                self.assertEqual((out.payload, out.confidence), (ref.payload, ref.confidence))
                continue
            buffer = min(0.99, max(0.35, 0.82 * buffer + 0.18 * ref.confidence))
            self.assertEqual(out.confidence, min(0.98, max(0.50, 0.5 * ref.confidence + 0.5 * buffer)))

    def test_replay_test_catches_a_two_way_shell(self) -> None:
        load_compose().build(ROOT, MYCONET)
        from myconet import MycoNetSocketAdapter
        from sim_env.recursive_organism_composition import GlionShell
        _, _, mismatches = replay(self, two_way_shell(GlionShell)(MycoNetSocketAdapter()), MycoNetSocketAdapter())
        self.assertGreater(mismatches, 0)

    def test_replay_test_catches_a_write_into_myconet_state(self) -> None:
        load_compose().build(ROOT, MYCONET)
        from myconet import MycoNetSocketAdapter
        from sim_env.recursive_organism_composition import GlionShell
        shell_class = state_write_shell(GlionShell)
        _, _, mismatches = replay(self, shell_class(MycoNetSocketAdapter()), MycoNetSocketAdapter())
        self.assertGreater(mismatches, 0)
        # Nothing different passes through the interface, so the feedback
        # check alone would call this shell one-way, although the writes do
        # happen in its runs: MycoNet's conductances move away from a plain
        # shell's.
        made = []

        def tracked():
            inner = MycoNetSocketAdapter()
            made.append(inner)
            return inner

        self.assertFalse(caught(feedback(shell_class, tracked)))
        plain = MycoNetSocketAdapter()
        feedback_run = Recorder(plain)
        shell = GlionShell(feedback_run)
        for i, p in enumerate(prompts(400)):
            ctx = context_for(i)
            shell.infer(p, dict(ctx) if ctx else None)
        self.assertEqual(len(made), 3)
        for inner in made:  # the own run and both changed runs
            self.assertNotEqual(inner.network.state.conductances, plain.network.state.conductances)

    def test_a_fixed_template_fails_replay_but_is_not_a_channel_back(self) -> None:
        load_compose().build(ROOT, MYCONET)
        from myconet import MycoNetSocketAdapter
        from sim_env.recursive_organism_composition import GlionShell
        shell_class = template_shell(GlionShell)
        _, _, mismatches = replay(self, shell_class(MycoNetSocketAdapter()), MycoNetSocketAdapter())
        self.assertGreater(mismatches, 0)
        self.assertFalse(caught(feedback(shell_class, MycoNetSocketAdapter)))

    def test_shell_passes_the_same_inputs_whatever_myconet_answers(self) -> None:
        # The feedback check: change MycoNet's answers (every part the shell
        # reads, refusals included), and what the shell passes to MycoNet stays
        # the same: no feedback is found under these changes.
        load_compose().build(ROOT, MYCONET)
        from myconet import MycoNetSocketAdapter
        from sim_env.recursive_organism_composition import GlionShell
        runs = feedback(GlionShell, MycoNetSocketAdapter)
        self.assertGreater(len(runs["own"]), 100)
        for change in CHANGES:
            self.assertEqual(runs[change], runs["own"], change)

    def test_feedback_check_catches_every_two_way_control(self) -> None:
        load_compose().build(ROOT, MYCONET)
        from myconet import MycoNetSocketAdapter
        from sim_env.recursive_organism_composition import GlionShell
        for name, shell_class in two_way_controls(GlionShell).items():
            with self.subTest(control=name):
                self.assertTrue(caught(feedback(shell_class, MycoNetSocketAdapter)), name)

    def test_shell_holds_any_order1_model(self) -> None:
        compose = load_compose()
        compose.build(ROOT, MYCONET)
        from fractal_chem.order1_interface import ModelCapability, ModelOutput
        from sim_env.recursive_organism_composition import GlionShell

        class Constant:
            capability = ModelCapability(model_id="constant")

            def infer(self, prompt, context=None):
                return ModelOutput(payload="SAME", confidence=0.7, metadata={})

        shell = GlionShell(Constant())
        self.assertEqual(shell.canonical_name, "Glion[constant]")
        self.assertEqual(shell.infer("any text").payload, "GLION_WRAP(SAME)")


if __name__ == "__main__":
    unittest.main()
