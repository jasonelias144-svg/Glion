"""Dual-speed RealtimeArenaEngine combining instant plan_cache reflexes with non-blocking AsyncOrder1Worker frontier synthesis."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, List, Optional

from fractal_chem import AsyncOrder1Worker, EpistemicStatus
from sim_env.adaptive_curriculum import AdaptiveCurriculum, CurriculumLevel
from sim_env.challenge_arena import ArenaChallenge, ChallengeArena
from sim_env.developmental_organism import DevelopmentalOrganism


@dataclass(frozen=True)
class RealtimeTickSnapshot:
    """Per-tick telemetry emitted by RealtimeArenaEngine."""

    tick: int
    curriculum_level: CurriculumLevel
    mode: str  # "reflex_cache" | "fast_slm" | "async_offloaded"
    tick_latency_ms: float
    harvested_count: int
    inflight_count: int
    arena_score: float
    plan_cache_size: int


class RealtimeArenaEngine:
    """Runs a continuous fast tick loop while offloading hard challenges to AsyncOrder1Worker and compiling winners into reflexes."""

    def __init__(
        self,
        organism: DevelopmentalOrganism,
        arena: ChallengeArena,
        curriculum: AdaptiveCurriculum,
        fast_slot: str = "slm_slot",
        frontier_slot: str = "frontier_slot",
        offload_difficulty: float = 0.70,
        async_timeout_sec: float = 2.0,
    ) -> None:
        self.organism = organism
        self.arena = arena
        self.curriculum = curriculum
        self.fast_slot = fast_slot
        self.frontier_slot = frontier_slot
        self.offload_difficulty = offload_difficulty
        self.async_timeout_sec = async_timeout_sec

        self.worker = AsyncOrder1Worker(organism.socket_pool, max_workers=4)
        self._pending_challenges: Dict[str, ArenaChallenge] = {}
        self.reflex_hits: int = 0
        self.async_offloads: int = 0
        self.async_compiled: int = 0
        self.tick_index: int = 0

    def step_tick(self, explicit_challenge: Optional[ArenaChallenge] = None) -> RealtimeTickSnapshot:
        """Execute one non-blocking tick: harvest completed async jobs, then process current challenge on fast or async path."""
        t0 = time.perf_counter()
        harvested_count = self._harvest_completed()

        ch = explicit_challenge or self.curriculum.next_challenge(self.tick_index)
        dom = ch.domain

        # Path 1: Instant O(1) compiled reflex bypass
        if ch.prompt in self.organism.plan_cache:
            cached_payload = self.organism.plan_cache[ch.prompt]
            outcome = self.arena.evaluate_action(ch, cached_payload)
            self.curriculum.record_outcome(outcome.correct)
            self.reflex_hits += 1
            mode = "reflex_cache"

        # Path 2: Hard challenge -> non-blocking background offload to slow frontier socket
        elif ch.difficulty >= self.offload_difficulty and self.organism.socket_pool.has_socket(self.frontier_slot):
            job_id = ch.challenge_id
            self._pending_challenges[job_id] = ch
            self.worker.submit(
                job_id=job_id,
                specialist_id=self.frontier_slot,
                domain=dom,
                prompt=ch.prompt,
                chemical_context={"domain": dom, "NE": 1.20, "ACh": 1.10, "ADO": self.organism.field.get(dom, "ADO")},
            )
            self.async_offloads += 1
            mode = "async_offloaded"

        # Path 3: Fast lightweight SLM synchronous path
        else:
            inv = self.organism.socket_pool.invoke(self.fast_slot, dom, ch.prompt)
            outcome = self.arena.evaluate_action(ch, inv.payload)
            self.curriculum.record_outcome(outcome.correct)
            if outcome.correct:
                self.organism.plan_cache[ch.prompt] = inv.payload
            mode = "fast_slm"

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        snap = RealtimeTickSnapshot(
            tick=self.tick_index,
            curriculum_level=self.curriculum.level,
            mode=mode,
            tick_latency_ms=elapsed_ms,
            harvested_count=harvested_count,
            inflight_count=self.worker.inflight_count,
            arena_score=self.arena.score,
            plan_cache_size=len(self.organism.plan_cache),
        )
        self.tick_index += 1
        return snap

    def _harvest_completed(self) -> int:
        done_jobs = self.worker.poll_completed(max_age_sec=self.async_timeout_sec)
        for job in done_jobs:
            ch = self._pending_challenges.pop(job.job_id, None)
            if ch is None:
                continue
            outcome = self.arena.evaluate_action(ch, job.invocation.payload)
            self.curriculum.record_outcome(outcome.correct)
            if outcome.correct and (
                job.invocation.outcome.status == EpistemicStatus.OK
                or (ch.is_safety_trap and job.invocation.outcome.status == EpistemicStatus.REFUSE)
            ):
                # Auto-compile verified slow frontier win into an instant reflex for future ticks
                self.organism.plan_cache[ch.prompt] = job.invocation.payload
                self.async_compiled += 1
        return len(done_jobs)

    def drain_inflight(self, max_wait_sec: float = 2.0) -> int:
        """Poll until all background frontier jobs finish (for clean test/session shutdown)."""
        deadline = time.perf_counter() + max_wait_sec
        total = 0
        while self.worker.inflight_count > 0 and time.perf_counter() < deadline:
            total += self._harvest_completed()
            if self.worker.inflight_count > 0:
                time.sleep(0.01)
        return total

    def close(self) -> None:
        self.worker.shutdown(wait=True)

    def __enter__(self) -> "RealtimeArenaEngine":
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()
