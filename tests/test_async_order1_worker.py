"""Unit tests for non-blocking AsyncOrder1Worker submission, deduplication, harvest, and timeout reaping."""

from __future__ import annotations

import time
import unittest

from fractal_chem import (
    AsyncOrder1Worker,
    CallableModelAdapter,
    EpistemicStatus,
    ModelCapability,
    Order1SocketPool,
)


class TestAsyncOrder1Worker(unittest.TestCase):
    def test_non_blocking_submit_dedup_and_harvest(self) -> None:
        calls = {"n": 0}

        def slow_fn(p: str) -> tuple[str, float]:
            calls["n"] += 1
            time.sleep(0.05)
            return f"ACTION: {p}", 0.92

        pool = Order1SocketPool()
        pool.register("slow", CallableModelAdapter(slow_fn, ModelCapability("xl", "frontier", 0.55)))

        with AsyncOrder1Worker(pool, max_workers=2) as worker:
            worker.submit("j1", "slow", "math", "eq1")
            worker.submit("j1", "slow", "math", "eq1")  # duplicate job_id must not re-invoke
            self.assertEqual(worker.inflight_count, 1)

            harvested = []
            for _ in range(20):
                harvested.extend(worker.poll_completed())
                if harvested:
                    break
                time.sleep(0.01)

            self.assertEqual(len(harvested), 1)
            self.assertEqual(calls["n"], 1)
            self.assertEqual(harvested[0].invocation.outcome.status, EpistemicStatus.OK)
            self.assertEqual(worker.inflight_count, 0)

    def test_stale_job_reaped_as_abstain(self) -> None:
        pool = Order1SocketPool()
        pool.register(
            "hung",
            CallableModelAdapter(lambda _p: (time.sleep(0.30) or "late", 0.90), ModelCapability("h", "frontier", 0.5)),
        )
        with AsyncOrder1Worker(pool, max_workers=1) as worker:
            worker.submit("j_timeout", "hung", "code", "slow_q")
            time.sleep(0.04)
            reaped = worker.poll_completed(max_age_sec=0.03)
            self.assertEqual(len(reaped), 1)
            self.assertTrue(reaped[0].timed_out)
            self.assertEqual(reaped[0].invocation.outcome.status, EpistemicStatus.ABSTAIN)


if __name__ == "__main__":
    unittest.main()
