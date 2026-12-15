"""Verification Suite 25: Non-blocking AsyncOrder1Worker decoupling a fast tick loop from a slow frontier socket."""

from __future__ import annotations

import time

from fractal_chem import (
    AsyncOrder1Worker,
    CallableModelAdapter,
    EpistemicStatus,
    ModelCapability,
    Order1SocketPool,
)


def main() -> None:
    pool = Order1SocketPool()

    def slow_frontier(prompt: str) -> tuple[str, float]:
        time.sleep(0.12)  # 120 ms slow frontier call (8x slower than a 15 ms tick)
        return f"ACTION: frontier_solved({prompt})", 0.94

    def hung_endpoint(_prompt: str) -> tuple[str, float]:
        time.sleep(0.50)
        return "ACTION: too_late", 0.90

    pool.register("frontier_slow", CallableModelAdapter(slow_frontier, ModelCapability("xl-70b", "frontier", 0.55)))
    pool.register("hung_slot", CallableModelAdapter(hung_endpoint, ModelCapability("hung-api", "frontier", 0.55)))

    with AsyncOrder1Worker(pool, max_workers=2) as worker:
        # 1. Non-blocking submission + fast 15ms tick loop running uninterrupted
        t0 = time.perf_counter()
        worker.submit("job_proof", "frontier_slow", "math", "prove_theorem")
        submit_ms = (time.perf_counter() - t0) * 1000.0
        assert submit_ms < 15.0, f"Submit blocked too long: {submit_ms:.2f} ms"

        fast_ticks_while_waiting = 0
        harvested = []
        for _tick in range(20):
            done = worker.poll_completed()
            if done:
                harvested.extend(done)
                break
            fast_ticks_while_waiting += 1
            time.sleep(0.015)

        assert fast_ticks_while_waiting >= 4, "Fast loop should execute multiple ticks while slow socket runs"
        assert len(harvested) == 1 and not harvested[0].timed_out
        assert harvested[0].invocation.outcome.status == EpistemicStatus.OK
        print(
            f"[PASS] Non-Blocking Frontier Offload: submit={submit_ms:.2f}ms, "
            f"unblocked_fast_ticks={fast_ticks_while_waiting}, harvested_ms={harvested[0].elapsed_ms:.1f}ms"
        )

        # 2. Stale/hung background socket reaped cleanly as EpistemicStatus.ABSTAIN
        worker.submit("job_hung", "hung_slot", "math", "never_returns")
        time.sleep(0.06)
        reaped = worker.poll_completed(max_age_sec=0.05)
        assert len(reaped) == 1 and reaped[0].timed_out
        assert reaped[0].invocation.outcome.status == EpistemicStatus.ABSTAIN
        print(f"[PASS] Stale Async Timeout Reaping: timed_out={reaped[0].timed_out}, status={reaped[0].invocation.outcome.status.name}")

    print("All non-blocking AsyncOrder1Worker checks passed.")


if __name__ == "__main__":
    main()
