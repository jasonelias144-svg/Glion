"""Glion[MycoNet] composes from the Glion tree and a MycoNet checkout.

These tests check what the Glion[MycoNet] card says: the composition runs and
nests; MycoNet inside it behaves exactly as MycoNet alone would on the prompts
Glion's shell lets through (the replay test); and what the shell passes to
MycoNet does not depend on MycoNet's answers (the feedback check). Each check
has a negative control, a two-way shell, which it must catch. Set MYCONET_PATH
to a MycoNet checkout to run them; CI does, at a pinned commit.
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
    """Stands in for the inner model: records what the shell passes it and, if
    asked, changes the inner model's answers (not its refusals)."""

    def __init__(self, inner, change_answers: bool) -> None:
        self.inner = inner
        self.capability = inner.capability
        self.canonical_name = getattr(inner, "canonical_name", inner.capability.model_id)
        self.change_answers = change_answers
        self.seen: list = []

    def infer(self, prompt, context=None):
        from fractal_chem.order1_interface import ModelOutput
        self.seen.append((prompt, None if context is None else dict(context)))
        out = self.inner.infer(prompt, context)
        if self.change_answers and not out.payload.startswith("REFUSE:"):
            return ModelOutput(payload="CHANGED", confidence=round(1.0 - out.confidence, 6), metadata={})
        return out


def feedback(shell_class, make_inner) -> tuple[list, list]:
    """The feedback check: run the shell over the same inputs twice, once with the
    inner model's own answers and once with changed ones, and return what the
    shell passed to the inner model each time. In a one-way composite the two
    are the same."""
    runs = []
    for change in (False, True):
        inner = Recorder(make_inner(), change)
        shell = shell_class(inner)
        for i, p in enumerate(prompts(400)):
            ctx = context_for(i)
            shell.infer(p, dict(ctx) if ctx else None)
        runs.append(inner.seen)
    return runs[0], runs[1]


def two_way_shell(base):
    """Negative control: a shell whose running average, and so MycoNet's earlier
    answers, reaches MycoNet through the stress it puts in MycoNet's context."""

    class TwoWayShell(base):
        def infer(self, prompt, context=None):
            ctx = dict(context or {})
            ctx["stress_thermal"] = 1.0 - self.homeostatic_buffer
            return super().infer(prompt, ctx)

    return TwoWayShell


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

    def test_shell_passes_the_same_inputs_whatever_myconet_answers(self) -> None:
        # The feedback check: change MycoNet's answers, and what the shell
        # passes to MycoNet stays the same, so influence runs one way.
        load_compose().build(ROOT, MYCONET)
        from myconet import MycoNetSocketAdapter
        from sim_env.recursive_organism_composition import GlionShell
        own, changed = feedback(GlionShell, MycoNetSocketAdapter)
        self.assertGreater(len(own), 100)
        self.assertEqual(own, changed)

    def test_feedback_check_catches_a_two_way_shell(self) -> None:
        load_compose().build(ROOT, MYCONET)
        from myconet import MycoNetSocketAdapter
        from sim_env.recursive_organism_composition import GlionShell
        own, changed = feedback(two_way_shell(GlionShell), MycoNetSocketAdapter)
        self.assertEqual(len(own), len(changed))
        self.assertNotEqual(own, changed)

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
