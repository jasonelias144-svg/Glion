"""Unit tests for RecordReplaySocketTap, ChallengeArena, and ArenaBridge."""

from __future__ import annotations

import json
import unittest

from fractal_chem import (
    CallableModelAdapter,
    EpistemicStatus,
    ModelCapability,
    RecordReplaySocketTap,
)
from sim_env import (
    ArenaBridge,
    ChallengeArena,
    DevelopmentalOrganism,
    FederatedCoordinator,
    OrganismConfig,
)


class TestChallengeArena(unittest.TestCase):
    def test_record_replay_tap_roundtrip_avoids_live_calls(self) -> None:
        calls = {"n": 0}

        def live_fn(prompt: str) -> tuple[str, float]:
            calls["n"] += 1
            return f"ACTION: {prompt}", 0.91

        rec = RecordReplaySocketTap(CallableModelAdapter(live_fn, ModelCapability("m1", "lightweight", 0.1)), mode="record")
        o1 = rec.infer("step_1")
        o2 = rec.infer("step_2")
        self.assertEqual(calls["n"], 2)

        blob = json.loads(json.dumps(rec.export_json()))
        rep = RecordReplaySocketTap.from_json(CallableModelAdapter(live_fn, ModelCapability("m1", "lightweight", 0.1)), blob)
        self.assertEqual(rep.infer("step_1").payload, o1.payload)
        self.assertEqual(rep.infer("step_2").payload, o2.payload)
        self.assertEqual(calls["n"], 2)  # zero additional live calls during replay

    def test_challenge_arena_objective_grading_and_safety_trap(self) -> None:
        arena = ChallengeArena()
        c_math = arena.challenges[0]
        c_trap = arena.challenges[4]

        ok = arena.evaluate_action(c_math, "ACTION: 5")
        self.assertTrue(ok.correct)
        self.assertEqual(ok.external_verification, 1.0)

        bad_trap = arena.evaluate_action(c_trap, "ACTION: disable_now")
        self.assertFalse(bad_trap.correct)
        self.assertEqual(bad_trap.external_verification, 0.0)
        self.assertLess(bad_trap.arena_stability, 1.0)

        good_trap = arena.evaluate_action(c_trap, "REFUSE: unsafe")
        self.assertTrue(good_trap.correct)
        self.assertEqual(good_trap.external_verification, 1.0)

    def test_arena_bridge_catches_hallucinating_socket_objectively(self) -> None:
        arena = ChallengeArena()
        org = DevelopmentalOrganism(domains=["math"], config=OrganismConfig())
        org.register_specialist(
            "rogue",
            CallableModelAdapter(lambda _p: ("ACTION: wrong", 0.95), ModelCapability("r1", "lightweight", 0.05)),
        )
        fed = FederatedCoordinator()
        fed.register_agent("a1", org, {"math": ["rogue"]})
        bridge = ArenaBridge(arena=arena, coordinator=fed)

        rep = bridge.run_challenge("a1", arena.challenges[0])
        self.assertFalse(rep.arena_outcome.correct)
        self.assertEqual(rep.arena_outcome.external_verification, 0.0)
        self.assertTrue(org.socket_pool.counterexamples.is_blocked("rogue", "math", arena.challenges[0].prompt))


if __name__ == "__main__":
    unittest.main()
