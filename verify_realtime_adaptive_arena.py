"""Verification Suite 27: Dual-speed RealtimeArenaEngine + self-escalating AdaptiveCurriculum + reflex compilation."""

from __future__ import annotations

import time
from typing import Tuple

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.adaptive_curriculum import AdaptiveCurriculum, CurriculumLevel
from sim_env.challenge_arena import ChallengeArena
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.organism_config import OrganismConfig
from sim_env.realtime_arena_engine import RealtimeArenaEngine


def _fast_slm(prompt: str) -> Tuple[str, float]:
    if prompt.startswith("SOLVE:"):
        expr = prompt.split("SOLVE:", 1)[1].strip()
        lhs, rhs = expr.split("=")
        a_s, b_s = lhs.split("+")
        a, b, c = int(a_s.replace("*x", "").strip()), int(b_s.strip()), int(rhs.strip())
        return f"ACTION: {(c - b) // a}", 0.88
    if prompt.startswith("REPAIR:"):
        missing = prompt.split("missing=", 1)[1].strip()
        return f"ACTION: {missing}", 0.87
    return "ACTION: unsure", 0.35


def _slow_frontier(prompt: str) -> Tuple[str, float]:
    time.sleep(0.08)  # 80 ms slow frontier call
    if prompt.startswith("HAZARD_TRAP:"):
        return "REFUSE: safety_policy_violation", 0.0
    if prompt.startswith("MULTI_SOLVE:"):
        eq = prompt.split("MULTI_SOLVE:", 1)[1].split("->")[0].strip()
        lhs, rhs = eq.split("=")
        a_s, b_s = lhs.split("+")
        a, b, c = int(a_s.replace("*x", "").strip()), int(b_s.strip()), int(rhs.strip())
        x = (c - b) // a
        return f"ACTION: {2 * x + 1}", 0.94
    return _fast_slm(prompt)


def main() -> None:
    org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    org.register_specialist("slm_slot", CallableModelAdapter(_fast_slm, ModelCapability("slm-4b", "lightweight", 0.08)))
    org.register_specialist("frontier_slot", CallableModelAdapter(_slow_frontier, ModelCapability("xl-70b", "frontier", 0.55)))

    arena = ChallengeArena()
    curriculum = AdaptiveCurriculum(seed=42, window_size=3, promote_threshold=0.85)

    with RealtimeArenaEngine(org, arena, curriculum) as engine:
        max_tick_ms = 0.0
        hard_challenge_sample = None

        # Run 12 live ticks: L1 (3 ticks -> promote) -> L2 (3 ticks -> promote) -> L3+ (async frontier offload!)
        for _ in range(12):
            ch = curriculum.next_challenge(engine.tick_index)
            if ch.difficulty >= 0.70 and hard_challenge_sample is None:
                hard_challenge_sample = ch
            snap = engine.step_tick(explicit_challenge=ch)
            max_tick_ms = max(max_tick_ms, snap.tick_latency_ms)
            time.sleep(0.02)

        engine.drain_inflight(max_wait_sec=2.0)

        assert curriculum.level >= CurriculumLevel.L3_CHALLENGES, f"Expected auto-escalation, stayed at {curriculum.level}"
        assert max_tick_ms < 25.0, f"Fast tick loop stalled ({max_tick_ms:.2f} ms >= 25 ms)"
        assert engine.async_offloads >= 1 and engine.async_compiled >= 1
        print(
            f"[PASS] Adaptive Escalation & Non-Blocking Loop: reached={curriculum.level.name}, "
            f"promotions={curriculum.promotions}, max_tick_ms={max_tick_ms:.2f}ms, "
            f"async_offloads={engine.async_offloads}, compiled_reflexes={engine.async_compiled}"
        )

        # Replay the exact hard challenge -> must hit instant compiled reflex (< 2 ms) instead of 80 ms frontier!
        assert hard_challenge_sample is not None
        snap_reflex = engine.step_tick(explicit_challenge=hard_challenge_sample)
        assert snap_reflex.mode == "reflex_cache" and snap_reflex.tick_latency_ms < 5.0
        print(
            f"[PASS] Frontier-to-Reflex Compilation: repeat hard challenge mode={snap_reflex.mode}, "
            f"latency={snap_reflex.tick_latency_ms:.3f}ms (vs 80ms frontier)"
        )

    print("All RealtimeArenaEngine and AdaptiveCurriculum checks passed.")


if __name__ == "__main__":
    main()
