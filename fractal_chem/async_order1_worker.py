"""Non-blocking AsyncOrder1Worker decoupling fast simulation ticks from slow frontier HTTP Order-1 sockets."""

from __future__ import annotations

import time
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from fractal_chem.epistemic_status import EpistemicOutcome, EpistemicStatus
from fractal_chem.specialist_socket_pool import Order1SocketPool, SocketInvocation


@dataclass(frozen=True)
class PendingSocketJob:
    """Handle representing an in-flight background Order-1 socket invocation."""

    job_id: str
    specialist_id: str
    domain: str
    prompt: str
    submitted_at: float


@dataclass(frozen=True)
class CompletedSocketJob:
    """Harvested result of a completed or timed-out background Order-1 socket invocation."""

    job_id: str
    specialist_id: str
    domain: str
    prompt: str
    elapsed_ms: float
    invocation: SocketInvocation
    timed_out: bool = False


class AsyncOrder1Worker:
    """Runs slow Order-1 socket invocations in a bounded thread pool so fast tick loops never stall."""

    def __init__(self, socket_pool: Order1SocketPool, max_workers: int = 4) -> None:
        self.socket_pool = socket_pool
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="order1_async")
        self._inflight: Dict[str, tuple[PendingSocketJob, Future[SocketInvocation]]] = {}

    @property
    def inflight_count(self) -> int:
        return len(self._inflight)

    def submit(
        self,
        job_id: str,
        specialist_id: str,
        domain: str,
        prompt: str,
        chemical_context: Optional[Dict[str, Any]] = None,
    ) -> PendingSocketJob:
        """Submit an Order-1 socket call without blocking; deduplicates already in-flight job_ids."""
        if job_id in self._inflight:
            return self._inflight[job_id][0]

        job = PendingSocketJob(
            job_id=job_id,
            specialist_id=specialist_id,
            domain=domain,
            prompt=prompt,
            submitted_at=time.perf_counter(),
        )
        fut = self._executor.submit(
            self.socket_pool.invoke,
            specialist_id,
            domain,
            prompt,
            chemical_context,
        )
        self._inflight[job_id] = (job, fut)
        return job

    def poll_completed(self, max_age_sec: Optional[float] = None) -> List[CompletedSocketJob]:
        """Harvest all finished (or timed-out) jobs without blocking the caller's tick loop."""
        now = time.perf_counter()
        completed: List[CompletedSocketJob] = []
        done_ids: List[str] = []

        for job_id, (job, fut) in list(self._inflight.items()):
            elapsed_sec = now - job.submitted_at
            if fut.done():
                done_ids.append(job_id)
                inv = fut.result()
                completed.append(
                    CompletedSocketJob(
                        job_id=job.job_id,
                        specialist_id=job.specialist_id,
                        domain=job.domain,
                        prompt=job.prompt,
                        elapsed_ms=elapsed_sec * 1000.0,
                        invocation=inv,
                        timed_out=False,
                    )
                )
            elif max_age_sec is not None and elapsed_sec >= max_age_sec:
                done_ids.append(job_id)
                fut.cancel()
                timeout_inv = SocketInvocation(
                    specialist_id=job.specialist_id,
                    model_id="async_timeout",
                    tier="unknown",
                    payload="",
                    confidence=0.0,
                    metabolic_cost=0.0,
                    outcome=EpistemicOutcome(
                        status=EpistemicStatus.ABSTAIN,
                        specialist_id=job.specialist_id,
                        confidence=0.0,
                        reason="async_socket_timeout",
                    ),
                )
                completed.append(
                    CompletedSocketJob(
                        job_id=job.job_id,
                        specialist_id=job.specialist_id,
                        domain=job.domain,
                        prompt=job.prompt,
                        elapsed_ms=elapsed_sec * 1000.0,
                        invocation=timeout_inv,
                        timed_out=True,
                    )
                )

        for jid in done_ids:
            self._inflight.pop(jid, None)
        return completed

    def shutdown(self, wait: bool = True) -> None:
        self._executor.shutdown(wait=wait, cancel_futures=not wait)

    def __enter__(self) -> "AsyncOrder1Worker":
        return self

    def __exit__(self, *_args: Any) -> None:
        self.shutdown(wait=True)
