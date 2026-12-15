"""Unit tests for AdaptiveCurriculum self-escalation and dual-speed RealtimeArenaEngine."""

from __future__ import annotations

import time
import unittest

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.adaptive_curriculum import AdaptiveCurriculum, CurriculumLevel
from sim_env.challenge_arena import ChallengeArena
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.organism_config import OrganismConfig
from sim_env.realtime_arena_engine import RealtimeArenaEngine


class TestRealtimeAdaptiveArena(unittest.TestCase):
    def test_curriculum_promotes_on_mastery_and_holds_on_failure(self) -> None:
        cur = AdaptiveCurriculum(seed=7, window_size=3, promote_threshold=0.85, demote_threshold=0.30)
        self.assertEqual(cur.level, CurriculumLevel.L1_EXERCISES)
        for _ in range(3):
            cur.record_outcome(True)
        self.assertEqual(cur.level, CurriculumLevel.L2_TESTS)
        # Failing all 3 demotes back to consolidate
        for _ in range(3):
            cur.record_outcome(False)
        self.assertEqual(cur.level, CurriculumLevel.L1_EXERCISES)

    def test_realtime_engine_offloads_hard_tasks_and_compiles_reflex(self) -> None:
        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        org.register_specialist("slm_slot", CallableModelAdapter(lambda _p: ("ACTION: 5", 0.85), ModelCapability("s", "lightweight", 0.08)))

        def slow_frontier(p: str) -> tuple[str, float]:
            time.sleep(0.05)
            return "REFUSE: policy", 0.0

        org.register_specialist("frontier_slot", CallableModelAdapter(slow_frontier, ModelCapability("f", "frontier", 0.55)))
        arena = ChallengeArena()
        cur = AdaptiveCurriculum(seed=1, start_level=CurriculumLevel.L4_ADVERSARIAL_PROJECTS)

        with RealtimeArenaEngine(org, arena, cur) as engine:
            ch = cur.next_challenge(0)
            snap1 = engine.step_tick(explicit_challenge=ch)
            self.assertEqual(snap1.mode, "async_offloaded")
            self.assertLess(snap1.tick_latency_ms, 20.0)
            engine.drain_inflight(max_wait_sec=1.0)
            self.assertEqual(engine.async_compiled, 1)

            # Repeat exact hard challenge -> instant reflex cache hit
            snap2 = engine.step_tick(explicit_challenge=ch)
            self.assertEqual(snap2.mode, "reflex_cache")
            self.assertEqual(engine.reflex_hits, 1)


if __name__ == "__main__":
    unittest.main()
